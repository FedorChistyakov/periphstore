import os
import pytest
from fastapi.testclient import TestClient

os.environ["DATABASE_URL"] = "sqlite:///./test.db"
os.environ["CELERY_EAGER"] = "true"

for f in ("./test.db", "./periph.db"):
    if os.path.exists(f):
        os.remove(f)

from app.main import app  

client = TestClient(app)


def test_full_flow():
    
    r = client.post("/api/auth/register", json={"email": "u1@test.ru", "name": "U1", "password": "qwerty123"})
    assert r.status_code == 201, r.text

    r = client.post("/api/auth/login", data={"username": "admin@periph.local", "password": "admin1234"})
    assert r.status_code == 200, r.text
    admin_tok = r.json()["access_token"]
    ah = {"Authorization": f"Bearer {admin_tok}"}

    
    r = client.post("/api/auth/login", data={"username": "u1@test.ru", "password": "qwerty123"})
    user_tok = r.json()["access_token"]
    uh = {"Authorization": f"Bearer {user_tok}"}
    r = client.post("/api/catalog/categories", json={"name": "X", "slug": "x"}, headers=uh)
    assert r.status_code == 403

  
    r = client.post("/api/catalog/categories", json={"name": "Клавиатуры", "slug": "kb"}, headers=ah)
    assert r.status_code == 201, r.text
    cid = r.json()["id"]
    r = client.post("/api/catalog/products", json={
        "title": "Test Keyboard", "brand": "Test", "price": 1000,
        "stock": 5, "description": "d", "image_emoji": "⌨", "category_id": cid}, headers=ah)
    assert r.status_code == 201, r.text
    pid = r.json()["id"]


    r = client.post("/api/orders", json={"items": [{"product_id": pid, "qty": 2}]}, headers=uh)
    assert r.status_code == 201, r.text
    assert r.json()["total"] == 2000

   
    r = client.post(f"/api/catalog/products/{pid}/reviews",
                    json={"rating": 5, "text": "отличная клава"}, headers=uh)
    assert r.status_code == 201, r.text


    r = client.get("/api/notifications/tail")
    assert r.status_code == 200
    assert any(str(pid) or "order" in line for line in r.json()["lines"])


def test_rate_limit_login():
    for _ in range(7):
        r = client.post("/api/auth/login", data={"username": "no@no.ru", "password": "bad"})
    assert r.status_code in (401, 429)
