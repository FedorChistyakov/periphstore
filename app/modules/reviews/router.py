from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.core.deps import get_current_user
from app.db.session import get_db
from app.modules.auth.models import User
from app.modules.reviews.models import Review
from app.modules.reviews.schemas import ReviewIn, ReviewOut

router = APIRouter(tags=["reviews"])


@router.get("/catalog/products/{pid}/reviews", response_model=list[ReviewOut])
def list_reviews(pid: int, db: Session = Depends(get_db)):
    return db.query(Review).filter(Review.product_id == pid).order_by(Review.id.desc()).all()


@router.post("/catalog/products/{pid}/reviews", response_model=ReviewOut, status_code=201)
def add_review(pid: int, data: ReviewIn, db: Session = Depends(get_db), user: User = Depends(get_current_user)):
    r = Review(product_id=pid, user_id=user.id, rating=data.rating, text=data.text)
    db.add(r)
    db.commit()
    db.refresh(r)
    return r
