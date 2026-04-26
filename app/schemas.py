from pydantic import BaseModel, Field, EmailStr, constr, conint
from typing import Optional

class ProductBase(BaseModel):
    title: str
    price: float
    count: int

class ProductCreate(ProductBase):
    pass

class ProductResponse(ProductBase):
    id: int
    description: str = ""

    class Config:
        from_attributes = True

class ProductUpdate(BaseModel):
    description: str

class User(BaseModel):
    username: str
    age: conint(gt=18)
    email: EmailStr
    password: constr(min_length=8, max_length=16)
    phone: Optional[str] = 'Unknown'

class ErrorResponse(BaseModel):
    status_code: int
    error_type: str
    message: str
    details: Optional[str] = None