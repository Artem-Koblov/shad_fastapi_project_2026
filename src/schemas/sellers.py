from pydantic import BaseModel, EmailStr
from typing import Optional, List
from .books import ReturnedBook  

__all__ = [
    "SellerCreate",
    "SellerResponse",
    "SellerWithBooksResponse",
    "SellerUpdate",
]


class BaseSeller(BaseModel):
    first_name: str
    last_name: str
    e_mail: EmailStr


class SellerCreate(BaseSeller):
    password: str


class SellerResponse(BaseSeller):
    id: int
    
    class Config:
        from_attributes = True


class SellerWithBooksResponse(BaseSeller):
    id: int
    books: List[ReturnedBook] = []
    
    class Config:
        from_attributes = True


class SellerUpdate(BaseModel):
    first_name: Optional[str] = None
    last_name: Optional[str] = None
    e_mail: Optional[EmailStr] = None