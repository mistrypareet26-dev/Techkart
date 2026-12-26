import os
import tempfile

os.environ["SECRET_KEY"] = "test-only-secret-key-0123456789abcdef"
os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/test.db"

from fastapi.testclient import TestClient  

from app.database import SessionLocal  
from app.main import app 
from app.models import User  


def login(client, email):
    creds = {"email": email, "password": "password123"}
    user_id = client.post("/auth/register", json=creds).json()["id"]
    token = client.post("/auth/token", data={"username": email, "password": "password123"})
    return user_id, {"Authorization": f"Bearer {token.json()['access_token']}"}


def test_order_flow():
    with TestClient(app) as client:
        admin_id, admin = login(client, "admin@example.com")
        _, buyer = login(client, "buyer@example.com")
        product = {"name": "Mug", "price_rupees": 900, "stock": 3}
        assert client.post("/products", json=product, headers=buyer).status_code == 403
        with SessionLocal() as db:
            db.get(User, admin_id).is_admin = True
            db.commit()
        pid = client.post("/products", json=product, headers=admin).json()["id"]
        stock = lambda: client.get("/products").json()[0]["stock"]

        bad = {"items": [{"product_id": pid, "quantity": 1}, {"product_id": 999, "quantity": 1}]}
        assert client.post("/orders", json=bad, headers=buyer).status_code == 409
        assert stock() == 3

        order = client.post("/orders", json={"items": [{"product_id": pid, "quantity": 2}]},
                            headers=buyer).json()
        assert order["total_rupees"] == 1800 and stock() == 1
        url = f"/orders/{order['id']}/cancel"
        assert client.post(url, headers=admin).status_code == 404
        assert client.post(url, headers=buyer).status_code == 200
        assert client.post(url, headers=buyer).status_code == 409
        assert stock() == 3


def test_admin_features():
    with TestClient(app) as client:
        user_id, headers = login(client, "boss@example.com")
        assert client.get("/auth/me", headers=headers).json()["is_admin"] is False
        with SessionLocal() as db:
            db.get(User, user_id).is_admin = True
            db.commit()

        item = {"name": "Cable", "price_rupees": 100, "stock": 5}
        pid = client.post("/products", json=item, headers=headers).json()["id"]

        item["price_rupees"] = 150
        updated = client.put(f"/products/{pid}", json=item, headers=headers)
        assert updated.json()["price_rupees"] == 150
        assert client.delete(f"/products/{pid}", headers=headers).status_code == 204

        wrong = {"username": "boss@example.com", "password": "wrongpassword"}
        assert client.post("/auth/token", data=wrong).status_code == 401