from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Product
from ..schemas import ProductIn, ProductOut
from ..security import admin_user

router = APIRouter(prefix="/products", tags=["products"])


@router.get("", response_model=list[ProductOut])
def list_products(limit: int = Query(20, ge=1, le=100),
                  offset: int = Query(0, ge=0, le=1_000_000),
                  db: Session = Depends(get_db)):
    return db.scalars(select(Product).order_by(Product.id).limit(limit).offset(offset)).all()


@router.post("", response_model=ProductOut, status_code=201, dependencies=[Depends(admin_user)])
def create_product(data: ProductIn, db: Session = Depends(get_db)):
    product = Product(**data.model_dump())
    db.add(product)
    db.commit()
    return product
