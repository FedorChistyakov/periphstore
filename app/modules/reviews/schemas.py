from pydantic import BaseModel, Field


class ReviewIn(BaseModel):
    rating: int = Field(ge=1, le=5)
    text: str = ""


class ReviewOut(ReviewIn):
    id: int
    product_id: int
    user_id: int

    class Config:
        from_attributes = True
