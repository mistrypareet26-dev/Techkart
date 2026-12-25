# Shop API
E-commerce REST API built with FastAPI, SQLAlchemy and SQLite: JWT login, admin-managed products, and orders that cannot oversell stock.

## Setup (Python 3.10+)
```bash
python -m venv .venv && source .venv/bin/activate   # Windows: .venv\Scripts\activate
pip install -r requirements-dev.txt
export SECRET_KEY=$(python -c "import secrets; print(secrets.token_hex(32))")
uvicorn app.main:app --reload
```
PowerShell: `$env:SECRET_KEY = python -c "import secrets; print(secrets.token_hex(32))"`

Interactive docs: http://localhost:8000/docs. To create an admin, register, then run `python make_admin.py you@example.com`.

## Endpoints
| Method | Path | Access |
|---|---|---|
| POST | /auth/register, /auth/token | public |
| GET | /products | public |
| POST | /products | admin |
| POST, GET | /orders | logged in |
| POST | /orders/{id}/cancel | owner |

## Architecture
Request -> `routers/` (HTTP and business rules) -> `models.py` (ORM) -> SQLite. `schemas.py` validates input and output, `security.py` handles passwords and tokens, `database.py` manages sessions.

## Database schema
- **users**: id, email (unique), password_hash, is_admin
- **products**: id, name, price_cents (> 0), stock (>= 0)
- **orders**: id, user_id -> users, status, total_cents, created_at
- **order_items**: id, order_id -> orders, product_id -> products, quantity, unit_price_cents

## Design decisions
- Prices are integer cents, copied to order items so later price changes don't alter past orders.
- Stock is checked and reduced in a single SQL statement; a failed order rolls back completely.

## Tests
`python -m pytest`

## Limitations
No payments, cart, rate limiting or database migrations yet.
