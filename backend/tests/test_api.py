import os

os.environ.setdefault("DATABASE_URL", "sqlite:///./test.db")  # CI overrides with PostgreSQL

import pytest
from fastapi.testclient import TestClient

from app.database import Base, SessionLocal, engine
from app.main import app
from app.models import Role, User
from app.security import hash_password

client = TestClient(app)


@pytest.fixture(autouse=True)
def fresh_db():
    Base.metadata.drop_all(bind=engine)
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    db.add(User(email="admin@t.com", full_name="A", hashed_password=hash_password("secret1"), role=Role.admin))
    db.commit()
    db.close()
    yield


def token(email, password):
    r = client.post("/api/auth/login", data={"username": email, "password": password})
    return {"Authorization": f"Bearer {r.json()['access_token']}"}


def register_user():
    client.post("/api/auth/register", json={"email": "u@t.com", "full_name": "U", "password": "secret1"})
    return token("u@t.com", "secret1")


def make_product(stock=5):
    r = client.post("/api/products", json={"name": "Phone", "price": 100, "stock": stock},
                    headers=token("admin@t.com", "secret1"))
    assert r.status_code == 201
    return r.json()["id"]


def test_register_and_me():
    h = register_user()
    assert client.get("/api/auth/me", headers=h).json()["email"] == "u@t.com"


def test_duplicate_email():
    register_user()
    r = client.post("/api/auth/register", json={"email": "u@t.com", "full_name": "U", "password": "secret1"})
    assert r.status_code == 409


def test_user_cannot_create_product():
    h = register_user()
    r = client.post("/api/products", json={"name": "X", "price": 1, "stock": 1}, headers=h)
    assert r.status_code == 403


def test_search_and_pagination():
    for _ in range(3):
        make_product()
    r = client.get("/api/products", params={"q": "pho", "size": 2})
    body = r.json()
    assert body["total"] == 3 and len(body["items"]) == 2


def test_order_decrements_stock_and_cancel_restocks():
    pid = make_product(stock=5)
    h = register_user()
    r = client.post("/api/orders", json={"items": [{"product_id": pid, "quantity": 2}],
                                         "shipping_address": "123 Street"}, headers=h)
    assert r.status_code == 201 and r.json()["total"] == 200
    assert client.get(f"/api/products/{pid}").json()["stock"] == 3
    client.post(f"/api/orders/{r.json()['id']}/cancel", headers=h)
    assert client.get(f"/api/products/{pid}").json()["stock"] == 5


def test_order_insufficient_stock():
    pid = make_product(stock=1)
    h = register_user()
    r = client.post("/api/orders", json={"items": [{"product_id": pid, "quantity": 2}],
                                         "shipping_address": "123 Street"}, headers=h)
    assert r.status_code == 400
    assert client.get(f"/api/products/{pid}").json()["stock"] == 1


def place_order(h, pid, qty=1):
    r = client.post("/api/orders", json={"items": [{"product_id": pid, "quantity": qty}],
                                         "shipping_address": "123 Street"}, headers=h)
    assert r.status_code == 201
    return r.json()["id"]


# ---- Profile / password ----
def test_update_profile_and_change_password():
    h = register_user()
    assert client.patch("/api/auth/me", json={"full_name": "New Name"}, headers=h).json()["full_name"] == "New Name"
    r = client.post("/api/auth/change-password", json={"current_password": "wrong1", "new_password": "newpass1"}, headers=h)
    assert r.status_code == 400
    r = client.post("/api/auth/change-password", json={"current_password": "secret1", "new_password": "newpass1"}, headers=h)
    assert r.status_code == 200
    assert client.post("/api/auth/login", data={"username": "u@t.com", "password": "newpass1"}).status_code == 200


def test_forgot_and_reset_password_single_use(monkeypatch):
    sent = []
    monkeypatch.setattr("app.routers.auth.send_email", lambda to, subj, body: sent.append(body))
    register_user()
    assert client.post("/api/auth/forgot-password", json={"email": "nobody@t.com"}).status_code == 200
    assert sent == []  # unknown email: same response, nothing sent
    client.post("/api/auth/forgot-password", json={"email": "u@t.com"})
    token = sent[0].split("token=")[1].split()[0]
    # a reset token must not work as a login token
    assert client.get("/api/auth/me", headers={"Authorization": f"Bearer {token}"}).status_code == 401
    assert client.post("/api/auth/reset-password", json={"token": token, "new_password": "brandnew"}).status_code == 200
    assert client.post("/api/auth/login", data={"username": "u@t.com", "password": "brandnew"}).status_code == 200
    # same link cannot be reused
    assert client.post("/api/auth/reset-password", json={"token": token, "new_password": "again12"}).status_code == 400


def test_order_sends_confirmation_email(monkeypatch):
    sent = []
    monkeypatch.setattr("app.routers.orders.send_email", lambda to, subj, body: sent.append((to, subj)))
    pid = make_product()
    oid = place_order(register_user(), pid)
    assert sent == [("u@t.com", f"[ShopLite] Xác nhận đơn hàng #{oid}")]


# ---- Reviews ----
def test_review_requires_purchase_and_once():
    pid = make_product()
    h = register_user()
    r = client.post(f"/api/products/{pid}/reviews", json={"rating": 5, "comment": "Great"}, headers=h)
    assert r.status_code == 403
    place_order(h, pid)
    assert client.post(f"/api/products/{pid}/reviews", json={"rating": 6}, headers=h).status_code == 422
    assert client.post(f"/api/products/{pid}/reviews", json={"rating": 4, "comment": "Good"}, headers=h).status_code == 201
    assert client.post(f"/api/products/{pid}/reviews", json={"rating": 5}, headers=h).status_code == 409
    body = client.get(f"/api/products/{pid}/reviews").json()
    assert body["count"] == 1 and body["average"] == 4 and body["items"][0]["user"]["full_name"] == "U"


# ---- Payments (Stripe mocked) ----
def test_stripe_checkout_and_webhook_marks_paid(monkeypatch):
    import types
    from app.config import settings
    monkeypatch.setattr(settings, "stripe_secret_key", "sk_test_x")
    monkeypatch.setattr("stripe.checkout.Session.create",
                        lambda **kw: types.SimpleNamespace(id="cs_test_1", url="https://checkout.stripe.com/x"))
    pid = make_product()
    h = register_user()
    oid = place_order(h, pid)
    r = client.post(f"/api/orders/{oid}/checkout", headers=h)
    assert r.status_code == 200 and r.json()["checkout_url"].startswith("https://checkout.stripe.com")

    # bad signature is rejected
    assert client.post("/api/payments/webhook", content=b"{}", headers={"Stripe-Signature": "bad"}).status_code == 400

    event = {"type": "checkout.session.completed", "data": {"object": {"id": "cs_test_1", "payment_status": "paid"}}}
    monkeypatch.setattr("stripe.Webhook.construct_event", lambda payload, sig, secret: event)
    assert client.post("/api/payments/webhook", content=b"{}", headers={"Stripe-Signature": "ok"}).status_code == 200
    assert client.get("/api/orders/me", headers=h).json()[0]["status"] == "paid"


def test_checkout_unavailable_without_stripe_key():
    pid = make_product()
    h = register_user()
    oid = place_order(h, pid)
    assert client.post(f"/api/orders/{oid}/checkout", headers=h).status_code == 503


def test_migrations_match_models(tmp_path, monkeypatch):
    """`alembic upgrade head` on an empty DB must produce exactly the models' schema."""
    from alembic import command
    from alembic.autogenerate import compare_metadata
    from alembic.config import Config
    from alembic.migration import MigrationContext
    from sqlalchemy import create_engine
    from app.config import settings
    from app.database import Base

    url = f"sqlite:///{tmp_path / 'm.db'}"
    monkeypatch.setattr(settings, "database_url", url)
    command.upgrade(Config("alembic.ini"), "head")
    with create_engine(url).connect() as conn:
        assert compare_metadata(MigrationContext.configure(conn), Base.metadata) == []
