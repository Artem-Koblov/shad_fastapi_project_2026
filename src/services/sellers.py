from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.orm import selectinload
from typing import Optional, List
from src.models.sellers import Seller
from src.schemas.sellers import SellerCreate, SellerUpdate
import bcrypt


class SellerService:
    def __init__(self, session: AsyncSession):
        self.session = session

    @staticmethod
    def _hash_password(password: str) -> str:
        password_bytes = password.encode('utf-8')
        salt = bcrypt.gensalt()
        hashed = bcrypt.hashpw(password_bytes, salt)
        return hashed.decode('utf-8')

    async def create_seller(self, seller_data: SellerCreate) -> Seller:
        """Создание нового продавца"""
        query = select(Seller).where(Seller.e_mail == seller_data.e_mail)
        result = await self.session.execute(query)
        existing = result.scalar_one_or_none()
        
        if existing:
            raise ValueError("Email already registered")
        
        hashed_password = self._hash_password(seller_data.password)
        
        new_seller = Seller(
            first_name=seller_data.first_name,
            last_name=seller_data.last_name,
            e_mail=seller_data.e_mail,
            password=hashed_password
        )
        
        self.session.add(new_seller)
        await self.session.commit()
        await self.session.refresh(new_seller)
        
        return new_seller

    async def get_all_sellers(self) -> List[Seller]:
        """Получение всех продавцов"""
        query = select(Seller)
        result = await self.session.execute(query)
        return result.scalars().all()

    async def get_seller_with_books(self, seller_id: int) -> Optional[Seller]:
        """Получение продавца с его книгами"""
        query = (
            select(Seller)
            .where(Seller.id == seller_id)
            .options(selectinload(Seller.books))
        )
        result = await self.session.execute(query)
        return result.scalar_one_or_none()

    async def update_seller(self, seller_id: int, update_data: SellerUpdate) -> Optional[Seller]:
        """Обновление данных продавца (без пароля)"""
        seller = await self.session.get(Seller, seller_id)
        if not seller:
            return None
        
        update_dict = update_data.dict(exclude_unset=True)
        for field, value in update_dict.items():
            setattr(seller, field, value)
        
        await self.session.commit()
        await self.session.refresh(seller)
        return seller

    async def delete_seller(self, seller_id: int) -> bool:
        """Удаление продавца (каскадно удалятся и его книги)"""
        seller = await self.session.get(Seller, seller_id)
        if not seller:
            return False
        
        await self.session.delete(seller)
        await self.session.commit()
        return True
