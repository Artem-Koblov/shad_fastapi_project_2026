from sqlalchemy import String, Integer, ForeignKey
from sqlalchemy.orm import Mapped, mapped_column, relationship
from typing import Optional

from .base import BaseModel

# ORM
class Book(BaseModel):
    __tablename__ = "books_table"

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100), nullable=False)
    author: Mapped[str] = mapped_column(String(50), nullable=False)
    year: Mapped[int] = mapped_column(nullable=True)
    pages: Mapped[int]

    seller_id: Mapped[Optional[int]] = mapped_column(
        Integer, 
        ForeignKey("sellers_table.id", ondelete="CASCADE"), 
        nullable=True  
    )
    
    seller: Mapped[Optional["Seller"]] = relationship(
        "Seller", 
        back_populates="books",
        lazy="selectin"
    )
