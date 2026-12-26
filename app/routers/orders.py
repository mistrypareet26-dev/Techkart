import logging
from collections import Counter

from fastapi import APIRouter, Depends, HTTPException, Path
from sqlalchemy import select, update
from sqlalchemy.orm import Session

from ..database import get_db
from ..models import Order, OrderItem, Product, User
from ..schemas import OrderIn, OrderOut
from ..security import current_user

router = APIRouter(prefix="/orders", tags=["orders"])
log = logging.getLogger(__name__)


@router.post("", response_model=OrderOut, status_code=201)
def place_order(data: OrderIn, user: User = Depends(current_user), db: Session = Depends(get_db)):
    wanted = Counter()
    for item in data.items:
        wanted[item.product_id] += item.quantity
    order = Order(user_id=user.id, total_rupees=0)
   
    for product_id, quantity in sorted(wanted.items()):
        
        price = db.scalar(
            update(Product)
            .where(Product.id == product_id, Product.stock >= quantity)
            .values(stock=Product.stock - quantity)
            .returning(Product.price_rupees))
        if price is None:
            raise HTTPException(409, f"Product {product_id} is missing or out of stock")
        order.items.append(OrderItem(product_id=product_id, quantity=quantity,
                                     unit_price_rupees=price))
        order.total_rupees += price * quantity
    db.add(order)
    db.commit()
    log.info("Order %s placed by user %s", order.id, user.id)
    return order


@router.get("", response_model=list[OrderOut])
def my_orders(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return db.scalars(select(Order).where(Order.user_id == user.id).order_by(Order.id)).all()


@router.post("/{order_id}/cancel", response_model=OrderOut)
def cancel_order(order_id: int = Path(gt=0, le=2_147_483_647),
                 user: User = Depends(current_user), db: Session = Depends(get_db)):
    order = db.get(Order, order_id)
    if not order or order.user_id != user.id:
        raise HTTPException(404, "Order not found")
    changed = db.execute(update(Order).where(Order.id == order_id, Order.status == "placed")
                         .values(status="cancelled")).rowcount
    if not changed:
        raise HTTPException(409, "Order is already cancelled")
    for item in order.items:
        db.execute(update(Product).where(Product.id == item.product_id)
                   .values(stock=Product.stock + item.quantity))
    db.commit()
    log.info("Order %s cancelled", order_id)
    return order
