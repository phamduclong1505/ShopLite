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


def test_deleted_product_is_hidden_but_kept_in_orders():
    pid = make_product()
    h, admin = register_user(), token("admin@t.com", "secret1")
    oid = place_order(h, pid)
    assert client.delete(f"/api/products/{pid}", headers=admin).status_code == 204
    assert client.get(f"/api/products/{pid}").status_code == 404
    assert client.get("/api/products").json()["total"] == 0
    r = client.post("/api/orders", json={"items": [{"product_id": pid, "quantity": 1}],
                                         "shipping_address": "123 Street"}, headers=h)
    assert r.status_code == 404
    assert client.get(f"/api/orders/{oid}", headers=h).json()["items"][0]["product"]["name"] == "Phone"
    assert client.get("/api/orders", headers=admin).status_code == 200


def test_seed_reviews_every_product_and_is_repeatable():
    import seed
    from app.models import Order, OrderItem, OrderStatus, Product, Review

    with SessionLocal() as db:  # seed.py creates its accounts only when there are no users
        db.query(User).delete()
        db.commit()
    seed.main()

    with SessionLocal() as db:
        counts = lambda: [db.query(m).count() for m in (User, Product, Order, Review)]
        before = counts()
        for p in db.query(Product):
            assert db.query(Review).filter_by(product_id=p.id).count() >= 3, p.name
        for r in db.query(Review):
            order = (db.query(Order).join(OrderItem).filter(
                Order.user_id == r.user_id, OrderItem.product_id == r.product_id,
                Order.status == OrderStatus.shipped).order_by(Order.created_at).first())
            assert order and order.created_at < r.created_at
        db.rollback()
        seed.main()
        assert counts() == before
    h = token("user@shoplite.dev", "user123")
    assert {o["status"] for o in client.get("/api/orders/me", headers=h).json()} == {s.value for s in OrderStatus}


# ---- Payments (Vietnam) ----
def place(h, pid, method, qty=1):
    r = client.post("/api/orders", json={"items": [{"product_id": pid, "quantity": qty}],
                                         "shipping_address": "123 Street", "payment_method": method}, headers=h)
    assert r.status_code == 201 and r.json()["payment_method"] == method
    return r.json()["id"]


def test_only_bank_transfer_accepted():
    pid = make_product()
    h = register_user()
    oid = place_order(h, pid)
    assert client.get(f"/api/orders/{oid}", headers=h).json()["payment_method"] == "bank_transfer"
    for m in ("cod", "vnpay"):
        r = client.post("/api/orders", json={"items": [{"product_id": pid, "quantity": 1}],
                                             "shipping_address": "123 Street", "payment_method": m}, headers=h)
        assert r.status_code == 422
    r = client.patch(f"/api/orders/{oid}/status", json={"status": "paid"}, headers=token("admin@t.com", "secret1"))
    assert r.json()["status"] == "paid" and r.json()["paid_at"]


def test_bank_transfer_qr_and_sepay_webhook(monkeypatch):
    from app.config import settings
    for k, v in {"bank_id": "MB", "bank_account_no": "0123456789", "bank_account_name": "SHOPLITE",
                 "sepay_api_key": "sk"}.items():
        monkeypatch.setattr(settings, k, v)
    pid = make_product()  # price 100
    h = register_user()
    oid = place(h, pid, "bank_transfer", qty=2)
    info = client.get(f"/api/orders/{oid}/bank-transfer", headers=h).json()
    assert info["amount"] == 200 and info["content"] == f"SL{oid}"
    assert info["qr_url"].startswith("https://img.vietqr.io/image/MB-0123456789-compact2.png?amount=200")

    tx = {"id": 1, "transferType": "in", "transferAmount": 200, "content": f"NGUYEN VAN A CK SL{oid} FT123", "code": None}
    url = "/api/payments/sepay/webhook"
    assert client.post(url, json=tx, headers={"Authorization": "Apikey wrong"}).status_code == 401
    underpaid = {**tx, "transferAmount": 150}
    client.post(url, json=underpaid, headers={"Authorization": "Apikey sk"})
    assert client.get(f"/api/orders/{oid}", headers=h).json()["status"] == "pending"
    assert client.post(url, json=tx, headers={"Authorization": "Apikey sk"}).json() == {"success": True}
    assert client.get(f"/api/orders/{oid}", headers=h).json()["status"] == "paid"
    # QR no longer available once paid
    assert client.get(f"/api/orders/{oid}/bank-transfer", headers=h).status_code == 400


def test_online_payment_unavailable_when_not_configured():
    pid = make_product()
    h = register_user()
    assert client.get(f"/api/orders/{place(h, pid, 'bank_transfer')}/bank-transfer", headers=h).status_code == 503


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


# ---- Google login (token verification mocked) ----
def _google(monkeypatch, **claims):
    from app.config import settings
    monkeypatch.setattr(settings, "google_client_id", "cid.apps.googleusercontent.com")
    base = {"iss": "https://accounts.google.com", "sub": "g-123", "email": "g@gmail.com",
            "email_verified": True, "name": "Gmail User"}
    monkeypatch.setattr("app.routers.auth.verify_google_token", lambda cred: {**base, **claims})


def test_google_login_creates_user_without_password(monkeypatch):
    _google(monkeypatch)
    assert client.get("/api/auth/providers").json()["google_client_id"] == "cid.apps.googleusercontent.com"
    r = client.post("/api/auth/google", json={"credential": "tok"})
    h = {"Authorization": f"Bearer {r.json()['access_token']}"}
    me = client.get("/api/auth/me", headers=h).json()
    assert me["email"] == "g@gmail.com" and me["full_name"] == "Gmail User" and me["has_password"] is False
    # no password login possible, but user can set one
    assert client.post("/api/auth/login", data={"username": "g@gmail.com", "password": ""}).status_code in (401, 422)
    assert client.post("/api/auth/change-password", json={"new_password": "mypass1"}, headers=h).status_code == 200
    assert client.post("/api/auth/login", data={"username": "g@gmail.com", "password": "mypass1"}).status_code == 200
    # second Google login returns the same account
    client.post("/api/auth/google", json={"credential": "tok"})
    from app.database import SessionLocal
    from app.models import User
    with SessionLocal() as db:
        assert db.query(User).filter_by(email="g@gmail.com").count() == 1


def test_google_login_links_existing_account(monkeypatch):
    register_user()
    _google(monkeypatch, email="U@T.com")
    r = client.post("/api/auth/google", json={"credential": "tok"})
    me = client.get("/api/auth/me", headers={"Authorization": f"Bearer {r.json()['access_token']}"}).json()
    assert me["email"] == "u@t.com" and me["has_password"] is True


def test_google_login_rejects_bad_tokens(monkeypatch):
    assert client.post("/api/auth/google", json={"credential": "x"}).status_code == 503  # not configured
    _google(monkeypatch, email_verified=False)
    assert client.post("/api/auth/google", json={"credential": "x"}).status_code == 401
    _google(monkeypatch, iss="evil.com")
    assert client.post("/api/auth/google", json={"credential": "x"}).status_code == 401

    def boom(cred):
        raise ValueError("Wrong signature")
    monkeypatch.setattr("app.routers.auth.verify_google_token", boom)
    assert client.post("/api/auth/google", json={"credential": "x"}).status_code == 401
