from pydantic import BaseModel, ConfigDict, Field


class Out(BaseModel):
    model_config = ConfigDict(from_attributes=True)


class UserIn(BaseModel):
    email: str = Field(max_length=254, pattern=r"^[^@\s]+@[^@\s]+\.[^@\s]+$")
    password: str = Field(min_length=8, max_length=128)


class ProductIn(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    price_rupees: int = Field(gt=0, le=100_000_000)
    stock: int = Field(ge=0, le=1_000_000)


class ProductOut(Out, ProductIn):
    id: int


class ItemIn(BaseModel):
    product_id: int = Field(gt=0, le=2_147_483_647)
    quantity: int = Field(gt=0, le=1000)


class OrderIn(BaseModel):
    items: list[ItemIn] = Field(min_length=1, max_length=50)


class ItemOut(Out):
    product_id: int
    quantity: int
    unit_price_rupees: int


class OrderOut(Out):
    id: int
    status: str
    total_rupees: int
    items: list[ItemOut]
