from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.modules.auth.models import User
from app.modules.catalog.models import Product
from app.modules.orders.models import Order, OrderItem
from app.modules.orders.schemas import ItemOut, OrderIn, OrderOut

router = APIRouter(prefix="/orders", tags=["orders"])


def _out(o: Order, db: Session) -> dict:
    items = []
    for it in o.items:
        p = db.query(Product).filter(Product.id == it.product_id).first()
        items.append({"product_id": it.product_id, "qty": it.qty, "price": it.price,
                      "title": p.title if p else ""})
    return {"id": o.id, "status": o.status, "total": o.total, "items": items}


@router.post("", response_model=OrderOut, status_code=201)
def create_order(data: OrderIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if not data.items:
        raise HTTPException(400, "empty order")
    order = Order(user_id=user.id, status="new", total=0)
    db.add(order)
    db.flush()
    total = 0.0
    for it in data.items:
        p = db.query(Product).filter(Product.id == it.product_id).first()
        if not p:
            raise HTTPException(400, f"bad product {it.product_id}")
        if p.stock < it.qty:
            raise HTTPException(400, f"not enough stock: {p.title}")
        p.stock -= it.qty
        db.add(OrderItem(order_id=order.id, product_id=p.id, qty=it.qty, price=p.price))
        total += p.price * it.qty
    order.total = round(total, 2)
    db.commit()
    db.refresh(order)
    # background notification (order confirmation)
    from app.worker.tasks import notify_order_created
    notify_order_created.delay(order.id, user.email)
    return _out(order, db)


@router.get("", response_model=list[OrderOut])
def my_orders(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    orders = db.query(Order).filter(Order.user_id == user.id).order_by(Order.id.desc()).all()
    return [_out(o, db) for o in orders]


@router.get("/all", response_model=list[OrderOut])
def all_orders(db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    if not user.is_admin:
        raise HTTPException(403, "admin only")
    orders = db.query(Order).order_by(Order.id.desc()).all()
    return [_out(o, db) for o in orders]
