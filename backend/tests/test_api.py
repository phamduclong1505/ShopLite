import os

os.environ["DATABASE_URL"] = "sqlite:///./test.db"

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
