# TechKart

An electronics e-commerce demo with a FastAPI backend and a React frontend.

## Features
- Registration and login with hashed passwords and one-hour JWT tokens
- Separate pages for login, products, cart and orders
- Admin-only adding, editing and deleting of products
- Orders that cannot oversell stock, with restocking on cancellation

## Tech stack
FastAPI, SQLAlchemy, React, Vite, pytest. SQLite locally, with PostgreSQL support through `DATABASE_URL`.

## Setup
Requires Python 3.10+ and Node.js (LTS).

### Backend (from the project root)
```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
pip install -r requirements-dev.txt
python -c "import secrets; open('.env','x').write('SECRET_KEY=' + secrets.token_hex(32))"
python -m uvicorn app.main:app --reload --env-file .env
```
On macOS or Linux, replace the first two commands with `python3 -m venv .venv` and `source .venv/bin/activate`. Create `.env` only once and never commit it.

API docs: http://localhost:8000/docs

### Frontend (in a second terminal)
```bash
cd frontend
npm install
npm run dev
```
Open http://localhost:5173.

### Create an admin
Register an account, then run:
```bash
python make_admin.py you@example.com
```

## API endpoints
| Method | Path | Access |
|---|---|---|
| POST | `/auth/register`, `/auth/token` | Public |
| GET | `/auth/me` | Logged in |
| GET | `/products` | Public |
| POST | `/products` | Admin |
| PUT, DELETE | `/products/{id}` | Admin |
| POST, GET | `/orders` | Logged in (own orders) |
| POST | `/orders/{id}/cancel` | Order owner |

The frontend requires login to show products, but `GET /products` itself is public.

## Architecture
```
React (frontend/src)
  └─ FastAPI routers (app/routers)   HTTP and business rules
       ├─ schemas.py                 input and output validation
       ├─ security.py                passwords, tokens, access control
       └─ models.py, database.py     ORM and sessions
            └─ SQLite or PostgreSQL
```

## Database schema
| Table | Columns |
|---|---|
| `users` | id, email (unique), password_hash, is_admin |
| `products` | id, name, price_rupees (> 0), stock (>= 0) |
| `orders` | id, user_id → users, status, total_rupees, created_at |
| `order_items` | id, order_id → orders, product_id → products, quantity, unit_price_rupees |

## Design decisions
- Prices are whole rupees stored as integers, avoiding floating-point errors.
- Order items keep the purchase price, so later price changes don't alter past orders.
- Stock is checked and reduced in one SQL statement, and a failed order rolls back completely.
- Products that appear in orders cannot be deleted, preserving order history.

## Tests
```bash
python -m pytest -v
```

## Limitations
- No payments, login rate limiting or database migrations
- The cart is cleared when the page is refreshed