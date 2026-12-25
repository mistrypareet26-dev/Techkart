"""Usage: python make_admin.py you@example.com (register first)."""
import sys

from sqlalchemy import update

from app.database import SessionLocal
from app.models import User

if len(sys.argv) != 2:
    sys.exit(__doc__)
with SessionLocal() as db:
    count = db.execute(update(User).where(User.email == sys.argv[1].lower())
                       .values(is_admin=True)).rowcount
    db.commit()
print("Done" if count else "No such user")
