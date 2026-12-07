from pydantic import BaseModel


class ItemIn(BaseModel):
    product_id: int
    qty: int = 1


class OrderIn(BaseModel):
    items: list[ItemIn]


class ItemOut(ItemIn):
    price: float
    title: str = ""


class OrderOut(BaseModel):
    id: int
    status: str
    total: float
    items: list[ItemOut]

    class Config:
        from_attributes = True
