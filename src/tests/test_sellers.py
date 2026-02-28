import pytest
from fastapi import status
from icecream import ic
from sqlalchemy import select

from src.models.sellers import Seller
from src.models.books import Book

API_V1_URL_PREFIX = "/api/v1/seller"


# Тест на ручку создающую продавца
@pytest.mark.asyncio()
async def test_create_seller(async_client):
    data = {
        "first_name": "John",
        "last_name": "Doe",
        "e_mail": "john.doe.create@example.com",
        "password": "password123"
    }
    response = await async_client.post(f"{API_V1_URL_PREFIX}/", json=data)

    assert response.status_code == status.HTTP_201_CREATED

    result_data = response.json()

    resp_seller_id = result_data.pop("id", None)
    assert resp_seller_id is not None, "Seller id not returned from endpoint"

    assert result_data == {
        "first_name": "John",
        "last_name": "Doe",
        "e_mail": "john.doe.create@example.com"
    }


@pytest.mark.asyncio()
async def test_create_seller_with_invalid_email(async_client):
    data = {
        "first_name": "John",
        "last_name": "Doe",
        "e_mail": "invalid-email",
        "password": "password123"
    }
    response = await async_client.post(f"{API_V1_URL_PREFIX}/", json=data)

    assert response.status_code == status.HTTP_422_UNPROCESSABLE_ENTITY


# Тест на ручку получения списка продавцов
@pytest.mark.asyncio()
async def test_get_all_sellers(db_session, async_client):
    # Создаем продавцов вручную
    seller = Seller(first_name="John", last_name="Doe", e_mail="john.getall1@example.com", password="password123")
    seller_2 = Seller(first_name="Jane", last_name="Smith", e_mail="jane.getall2@example.com", password="password456")

    db_session.add_all([seller, seller_2])
    await db_session.flush()

    response = await async_client.get(f"{API_V1_URL_PREFIX}/")

    assert response.status_code == status.HTTP_200_OK
    assert len(response.json()) >= 2

    # Проверяем, что наши созданные продавцы есть в ответе
    response_data = response.json()
    seller_ids = [s["id"] for s in response_data]
    assert seller.id in seller_ids
    assert seller_2.id in seller_ids


# Тест на ручку получения одного продавца с его книгами
@pytest.mark.asyncio()
async def test_get_seller_with_books(db_session, async_client):
    # Создаем продавца
    seller = Seller(first_name="John", last_name="Doe", e_mail="john.withbooks@example.com", password="password123")
    db_session.add(seller)
    await db_session.flush()
    
    # Создаем книги для продавца
    book = Book(author="Pushkin", title="Eugeny Onegin", year=2021, pages=104, seller_id=seller.id)
    book_2 = Book(author="Lermontov", title="Mziri", year=2021, pages=108, seller_id=seller.id)

    db_session.add_all([book, book_2])
    await db_session.flush()

    response = await async_client.get(f"{API_V1_URL_PREFIX}/{seller.id}")

    assert response.status_code == status.HTTP_200_OK

    # Проверяем интерфейс ответа, на который у нас есть контракт.
    assert response.json() == {
        "first_name": "John",
        "last_name": "Doe",
        "e_mail": "john.withbooks@example.com",
        "id": seller.id,
        "books": [
            {
                "title": "Eugeny Onegin",
                "author": "Pushkin",
                "year": 2021,
                "id": book.id,
                "pages": 104,
                "seller_id": seller.id,
            },
            {
                "title": "Mziri",
                "author": "Lermontov",
                "year": 2021,
                "id": book_2.id,
                "pages": 108,
                "seller_id": seller.id,
            },
        ]
    }


@pytest.mark.asyncio()
async def test_get_seller_with_books_no_books(db_session, async_client):
    # Создаем продавца без книг
    seller = Seller(first_name="John", last_name="Doe", e_mail="john.nobooks@example.com", password="password123")
    db_session.add(seller)
    await db_session.flush()

    response = await async_client.get(f"{API_V1_URL_PREFIX}/{seller.id}")

    assert response.status_code == status.HTTP_200_OK

    # Проверяем интерфейс ответа, на который у нас есть контракт.
    assert response.json() == {
        "first_name": "John",
        "last_name": "Doe",
        "e_mail": "john.nobooks@example.com",
        "id": seller.id,
        "books": []
    }


@pytest.mark.asyncio()
async def test_get_seller_with_wrong_id(db_session, async_client):
    # Создаем продавца вручную
    seller = Seller(first_name="John", last_name="Doe", e_mail="john.wrongid@example.com", password="password123")
    db_session.add(seller)
    await db_session.flush()

    response = await async_client.get(f"{API_V1_URL_PREFIX}/9999")

    assert response.status_code == status.HTTP_404_NOT_FOUND


# Тест на ручку обновления продавца
@pytest.mark.asyncio()
async def test_update_seller(db_session, async_client):
    # Создаем продавца вручную
    seller = Seller(first_name="John", last_name="Doe", e_mail="john.update@example.com", password="password123")
    db_session.add(seller)
    await db_session.flush()

    data = {
        "first_name": "Jane",
        "last_name": "Smith",
        "e_mail": "jane.smith.updated@example.com"
    }

    response = await async_client.put(
        f"{API_V1_URL_PREFIX}/{seller.id}",
        json=data,
    )

    assert response.status_code == status.HTTP_200_OK
    await db_session.flush()

    # Проверяем, что обновились все поля
    res = await db_session.get(Seller, seller.id)
    assert res.first_name == "Jane"
    assert res.last_name == "Smith"
    assert res.e_mail == "jane.smith.updated@example.com"
    assert res.id == seller.id


@pytest.mark.asyncio()
async def test_update_seller_partial(db_session, async_client):
    # Создаем продавца вручную
    seller = Seller(first_name="John", last_name="Doe", e_mail="john.partial@example.com", password="password123")
    db_session.add(seller)
    await db_session.flush()

    data = {
        "first_name": "Jane"
    }

    response = await async_client.put(
        f"{API_V1_URL_PREFIX}/{seller.id}",
        json=data,
    )

    assert response.status_code == status.HTTP_200_OK
    await db_session.flush()

    # Проверяем, что обновилось только указанное поле
    res = await db_session.get(Seller, seller.id)
    assert res.first_name == "Jane"
    assert res.last_name == "Doe"  # осталось без изменений
    assert res.e_mail == "john.partial@example.com"  # осталось без изменений
    assert res.id == seller.id


@pytest.mark.asyncio()
async def test_update_seller_with_wrong_id(db_session, async_client):
    # Создаем продавца вручную
    seller = Seller(first_name="John", last_name="Doe", e_mail="john.wrongupdate@example.com", password="password123")
    db_session.add(seller)
    await db_session.flush()

    data = {
        "first_name": "Jane",
        "last_name": "Smith",
        "e_mail": "jane.smith.wrong@example.com"
    }

    response = await async_client.put(
        f"{API_V1_URL_PREFIX}/9999",
        json=data,
    )

    assert response.status_code == status.HTTP_404_NOT_FOUND


# Тест на ручку удаления продавца
@pytest.mark.asyncio()
async def test_delete_seller(db_session, async_client):
    seller = Seller(first_name="John", last_name="Doe", e_mail="john.delete@example.com", password="password123")
    db_session.add(seller)
    await db_session.flush()
    ic(seller.id)

    response = await async_client.delete(f"{API_V1_URL_PREFIX}/{seller.id}")

    assert response.status_code == status.HTTP_204_NO_CONTENT

    await db_session.flush()
    # Проверяем, что конкретный продавец удален
    deleted_seller = await db_session.get(Seller, seller.id)
    assert deleted_seller is None


@pytest.mark.asyncio()
async def test_delete_seller_with_books(db_session, async_client):
    # Создаем продавца с книгами
    seller = Seller(first_name="John", last_name="Doe", e_mail="john.deletewithbooks@example.com", password="password123")
    db_session.add(seller)
    await db_session.flush()
    
    # Создаем книги для продавца
    book = Book(author="Pushkin", title="Eugeny Onegin", year=2021, pages=104, seller_id=seller.id)
    book_2 = Book(author="Lermontov", title="Mziri", year=2021, pages=108, seller_id=seller.id)

    db_session.add_all([book, book_2])
    await db_session.flush()

    response = await async_client.delete(f"{API_V1_URL_PREFIX}/{seller.id}")

    assert response.status_code == status.HTTP_204_NO_CONTENT

    await db_session.flush()
    
    # Проверяем, что конкретный продавец удален
    deleted_seller = await db_session.get(Seller, seller.id)
    assert deleted_seller is None
    
    # Проверяем, что книги этого продавца тоже удалены (cascade delete)
    deleted_book = await db_session.get(Book, book.id)
    deleted_book_2 = await db_session.get(Book, book_2.id)
    assert deleted_book is None
    assert deleted_book_2 is None


@pytest.mark.asyncio()
async def test_delete_seller_with_invalid_seller_id(db_session, async_client):
    seller = Seller(first_name="John", last_name="Doe", e_mail="john.invaliddelete@example.com", password="password123")
    db_session.add(seller)
    await db_session.flush()

    response = await async_client.delete(f"{API_V1_URL_PREFIX}/{seller.id + 1}")

    assert response.status_code == status.HTTP_404_NOT_FOUND
