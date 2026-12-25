import os
import tempfile

os.environ["SECRET_KEY"] = "test-only-secret-key-0123456789abcdef"
os.environ["DATABASE_URL"] = f"sqlite:///{tempfile.mkdtemp()}/test.db"

from fastapi.testclient import TestClient  # noqa: E402

from app.database import SessionLocal  # noqa: E402
from app.main import app  # noqa: E402
from app.models import User  # noqa: E402


def login(client, email):
    creds = {"email": email, "password": "password123"}
    user_id = client.post("/auth/register", json=creds).json()["id"]
    token = client.post("/auth/token", data={"username": email, "password": "password123"})
    return user_id, {"Authorization": f"Bearer {token.json()['access_token']}"}


def test_order_flow():
    with TestClient(app) as client:
        admin_id, admin = login(client, "admin@example.com")
        _, buyer = login(client, "buyer@example.com")
        product = {"name": "Mug", "price_cents": 900, "stock": 3}
        assert client.post("/products", json=product, headers=buyer).status_code == 403
        with SessionLocal() as db:
            db.get(User, admin_id).is_admin = True
            db.commit()
        pid = client.post("/products", json=product, headers=admin).json()["id"]
        stock = lambda: client.get("/products").json()[0]["stock"]

        # One failing line must undo the whole order.
        bad = {"items": [{"product_id": pid, "quantity": 1}, {"product_id": 999, "quantity": 1}]}
        assert client.post("/orders", json=bad, headers=buyer).status_code == 409
        assert stock() == 3

        order = client.post("/orders", json={"items": [{"product_id": pid, "quantity": 2}]},
                            headers=buyer).json()
        assert order["total_cents"] == 1800 and stock() == 1
        url = f"/orders/{order['id']}/cancel"
        assert client.post(url, headers=admin).status_code == 404
        assert client.post(url, headers=buyer).status_code == 200
        assert client.post(url, headers=buyer).status_code == 409
        assert stock() == 3
