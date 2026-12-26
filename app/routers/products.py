from fastapi import APIRouter, Depends, Query, HTTPException, Path
from sqlalchemy import select
from sqlalchemy.orm import Session
from sqlalchemy.exc import IntegrityError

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


@router.put("/{product_id}", response_model=ProductOut, dependencies=[Depends(admin_user)])
def update_product(data: ProductIn, product_id: int = Path(gt=0, le=2_147_483_647),
                   db: Session = Depends(get_db)):
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(404, "Product not found")
    for field, value in data.model_dump().items():
        setattr(product, field, value)
    db.commit()
    return product

@router.delete("/{product_id}", status_code=204, dependencies=[Depends(admin_user)])
def delete_product(product_id: int = Path(gt=0, le=2_147_483_647),
                   db: Session = Depends(get_db)):
    product = db.get(Product, product_id)
    if not product:
        raise HTTPException(404, "Product not found")
    db.delete(product)
    try:
        db.commit()
    except IntegrityError:
        raise HTTPException(409, "This product has orders, so it can't be deleted") from None