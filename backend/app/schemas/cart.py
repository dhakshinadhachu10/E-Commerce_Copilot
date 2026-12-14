from pydantic import BaseModel, Field


class CartItemIn(BaseModel):
    product_id: str
    quantity: int = Field(default=1, ge=1, le=50)


class CartItemUpdate(BaseModel):
    quantity: int = Field(ge=0, le=50)


class CartItemOut(BaseModel):
    product_id: str
    title: str
    brand: str
    category: str
    price: float
    stock: int
    image_url: str = ""
    quantity: int
    line_total: float


class CartOut(BaseModel):
    items: list[CartItemOut]
    item_count: int
    subtotal: float
