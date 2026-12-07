from pydantic import BaseModel


class CategoryIn(BaseModel):
    name: str
    slug: str


class CategoryOut(CategoryIn):
    id: int

    class Config:
        from_attributes = True


class ProductIn(BaseModel):
    title: str
    brand: str = ""
    price: float
    stock: int = 0
    description: str = ""
    image_emoji: str = "⌨"
    category_id: int


class ProductOut(ProductIn):
    id: int
    category_name: str = ""

    class Config:
        from_attributes = True
