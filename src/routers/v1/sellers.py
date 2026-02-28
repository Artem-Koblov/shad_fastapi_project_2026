from typing import Annotated, List
from fastapi import APIRouter, Depends, HTTPException, status, Response
from sqlalchemy.ext.asyncio import AsyncSession

from src.configurations.database import get_async_session
from src.schemas.sellers import (
    SellerCreate, 
    SellerResponse, 
    SellerWithBooksResponse, 
    SellerUpdate
)
from src.services.sellers import SellerService

sellers_router = APIRouter(prefix="/api/v1/seller", tags=["sellers"])

DBSession = Annotated[AsyncSession, Depends(get_async_session)]


@sellers_router.post("/", response_model=SellerResponse, status_code=status.HTTP_201_CREATED)
async def create_seller(seller_data: SellerCreate, session: DBSession):
    """Регистрация нового продавца"""
    try:
        new_seller = await SellerService(session).create_seller(seller_data)
        return new_seller
    except ValueError as e:
        raise HTTPException(status_code=400, detail=str(e))


@sellers_router.get("/", response_model=List[SellerResponse])
async def get_all_sellers(session: DBSession):
    """Получение списка всех продавцов (без паролей)"""
    sellers = await SellerService(session).get_all_sellers()
    return sellers


@sellers_router.get("/{seller_id}", response_model=SellerWithBooksResponse)
async def get_seller_with_books(seller_id: int, session: DBSession):
    """Получение продавца с его книгами"""
    seller = await SellerService(session).get_seller_with_books(seller_id)
    if not seller:
        raise HTTPException(status_code=404, detail="Seller not found")
    return seller


@sellers_router.put("/{seller_id}", response_model=SellerResponse)
async def update_seller(seller_id: int, update_data: SellerUpdate, session: DBSession):
    """Обновление данных продавца (без пароля)"""
    updated_seller = await SellerService(session).update_seller(seller_id, update_data)
    if not updated_seller:
        raise HTTPException(status_code=404, detail="Seller not found")
    return updated_seller


@sellers_router.delete("/{seller_id}", status_code=status.HTTP_204_NO_CONTENT)
async def delete_seller(seller_id: int, session: DBSession):
    """Удаление продавца вместе с его книгами"""
    deleted = await SellerService(session).delete_seller(seller_id)
    if not deleted:
        raise HTTPException(status_code=404, detail="Seller not found")
    return Response(status_code=status.HTTP_204_NO_CONTENT)