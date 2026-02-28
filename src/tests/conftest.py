"""Это модуль с фикстурами для пайтеста.
Фикстуры - это особые функции, которые не надо импортировать явно.
Сам пайтест подтягивает их по имени из файла conftest.py
"""

import asyncio
from typing import Generator

import httpx
import pytest
import pytest_asyncio
from icecream import ic
from sqlalchemy.ext.asyncio import async_sessionmaker, create_async_engine

from src.configurations.settings import settings
from src.models import books  # noqa
from src.models.base import BaseModel
from src.models.books import Book  # noqa F401

# Переопределяем движок для запуска тестов и подключаем его к тестовой базе.
# Используем более консервативные настройки для предотвращения проблем с соединениями
async_test_engine = create_async_engine(
    settings.database_test_url,
    echo=False,  # Отключаем echo для уменьшения вывода и потенциальных конфликтов
    pool_pre_ping=True,
    pool_recycle=300,  # Уменьшаем время жизни соединения
    pool_size=1,       # Ограничиваем размер пула
    max_overflow=0,    # Отключаем overflow
    connect_args={
        "command_timeout": 30,
        "server_settings": {
            "application_name": "test_app"
        }
    }
)

# Создаем фабрику сессий для тестового движка.
async_test_session = async_sessionmaker(async_test_engine, expire_on_commit=False, autoflush=False)


# Получаем цикл событий для асинхорнного потока выполнения задач.
@pytest_asyncio.fixture(scope="session")
def event_loop() -> Generator:
    """Create an instance of the default event loop for each test case."""
    loop = asyncio.new_event_loop()
    yield loop
    loop.close()


# Создаем таблицы в тестовой БД. Предварительно удаляя старые.
@pytest_asyncio.fixture(scope="session", autouse=True)
async def create_tables() -> None:
    """Create tables in DB."""
    await async_test_engine.dispose()
    async with async_test_engine.begin() as connection:
        await connection.run_sync(BaseModel.metadata.drop_all)
        await connection.run_sync(BaseModel.metadata.create_all)


# Создаем сессию для БД используемую для тестов с полной изоляцией
@pytest_asyncio.fixture(scope="function")
async def db_session():
    """Create a fresh database session for each test."""
    # Создаем отдельный engine для каждого теста для полной изоляции
    test_engine = create_async_engine(
        settings.database_test_url,
        echo=False,
        pool_pre_ping=True,
        pool_size=1,
        max_overflow=0,
        connect_args={
            "command_timeout": 30,
            "server_settings": {
                "application_name": f"test_app_{id(asyncio.current_task())}"
            }
        }
    )
    
    test_session = async_sessionmaker(test_engine, expire_on_commit=False, autoflush=False)
    
    try:
        async with test_session() as session:
            yield session
            await session.rollback()
    finally:
        await test_engine.dispose()


# Коллбэк для переопределения сессии в приложении
@pytest.fixture(scope="function")
def override_get_async_session(db_session):
    async def _override_get_async_session():
        yield db_session

    return _override_get_async_session


# Мы не можем создать 2 приложения (app) - это приведет к ошибкам.
# Поэтому, на время запуска тестов мы подменяем там зависимость с сессией
@pytest.fixture(scope="function")
def test_app(override_get_async_session):
    from src.configurations.database import get_async_session
    from src.main import app

    app.dependency_overrides[get_async_session] = override_get_async_session

    try:
        yield app
    finally:
        app.dependency_overrides.clear()


# создаем асинхронного клиента для ручек
@pytest_asyncio.fixture(scope="function")
async def async_client(test_app):
    transport = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(transport=transport, base_url="http://127.0.0.1:8000") as test_client:
        yield test_client
