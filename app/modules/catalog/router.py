from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy.orm import Session

from app.core.deps import require_admin
from app.db.session import get_db
from app.modules.catalog.models import Category, Product
from app.modules.catalog.schemas import CategoryIn, CategoryOut, ProductIn, ProductOut

router = APIRouter(prefix="/catalog", tags=["catalog"])


def _product_out(p: Product) -> dict:
    return {
        "id": p.id, "title": p.title, "brand": p.brand, "price": p.price,
        "stock": p.stock, "description": p.description, "image_emoji": p.image_emoji,
        "category_id": p.category_id, "category_name": p.category.name if p.category else "",
    }


@router.get("/categories", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db)):
    return db.query(Category).order_by(Category.name).all()


@router.post("/categories", response_model=CategoryOut, status_code=201)
def create_category(data: CategoryIn, db: Session = Depends(get_db), _=Depends(require_admin)):
    if db.query(Category).filter((Category.slug == data.slug) | (Category.name == data.name)).first():
        raise HTTPException(400, "category exists")
    c = Category(**data.model_dump())
    db.add(c)
    db.commit()
    db.refresh(c)
    return c


@router.get("/products", response_model=list[ProductOut])
def list_products(category_id: int | None = None, q: str | None = None, db: Session = Depends(get_db)):
    query = db.query(Product)
    if category_id:
        query = query.filter(Product.category_id == category_id)
    if q:
        query = query.filter(Product.title.ilike(f"%{q}%"))
    return [_product_out(p) for p in query.order_by(Product.id).all()]


@router.get("/products/{pid}", response_model=ProductOut)
def get_product(pid: int, db: Session = Depends(get_db)):
    p = db.query(Product).filter(Product.id == pid).first()
    if not p:
        raise HTTPException(404, "not found")
    return _product_out(p)


@router.post("/products", response_model=ProductOut, status_code=201)
def create_product(data: ProductIn, db: Session = Depends(get_db), _=Depends(require_admin)):
    if not db.query(Category).filter(Category.id == data.category_id).first():
        raise HTTPException(400, "bad category_id")
    p = Product(**data.model_dump())
    db.add(p)
    db.commit()
    db.refresh(p)
    return _product_out(p)


@router.delete("/products/{pid}", status_code=204)
def delete_product(pid: int, db: Session = Depends(get_db), _=Depends(require_admin)):
    p = db.query(Product).filter(Product.id == pid).first()
    if not p:
        raise HTTPException(404, "not found")
    db.delete(p)
    db.commit()
    return None
