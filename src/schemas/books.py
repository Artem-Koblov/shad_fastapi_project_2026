from pydantic import BaseModel, Field, field_validator
from pydantic_core import PydanticCustomError
from typing import Optional

__all__ = [
    "PatchBook",
    "IncomingBook",
    "ReturnedBook",
    "ReturnedAllBooks",
]


class BaseBook(BaseModel):
    title: str
    author: str
    year: int


class PatchBook(BaseModel):
    title: str | None = None
    author: str | None = None
    year: int | None = None
    pages: int | None = None
    seller_id: Optional[int] = None


class IncomingBook(BaseBook):
    pages: int = Field(
        default=100, alias="count_pages"
    )
    seller_id: Optional[int] = Field(default=None)

    @field_validator("year")
    @staticmethod
    def validate_year(val: int):
        if val < 2020:
            raise PydanticCustomError("Validation error", "Year is too old!")

        return val


class ReturnedBook(BaseBook):  # {"id": 1, "title": "Clean Code", ....}
    id: int
    pages: int
    seller_id: Optional[int] = None


class ReturnedAllBooks(BaseModel):
    books: list[ReturnedBook]
