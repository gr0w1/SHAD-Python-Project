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
from sqlalchemy.pool import NullPool

from src.configurations.settings import settings
from src.models import books, sellers  # noqa
from src.models.base import BaseModel
from src.models.books import Book  # noqa F401
from src.models.sellers import Seller  # noqa F401

async_test_engine = create_async_engine(
    settings.database_test_url,
    echo=True,
    poolclass=NullPool,
)

async_test_session = async_sessionmaker(
    async_test_engine,
    expire_on_commit=False,
    autoflush=False,
)


@pytest_asyncio.fixture(scope="session")
def event_loop() -> Generator:
    loop = asyncio.new_event_loop()
    yield loop
    try:
        loop.close()
    except Exception as e:
        ic(e)


@pytest_asyncio.fixture(scope="session", autouse=True)
async def create_tables() -> None:
    async with async_test_engine.begin() as connection:
        await connection.run_sync(BaseModel.metadata.drop_all)
        await connection.run_sync(BaseModel.metadata.create_all)


@pytest_asyncio.fixture(scope="function", autouse=True)
async def clean_db():
    async with async_test_engine.begin() as connection:
        await connection.run_sync(BaseModel.metadata.drop_all)
        await connection.run_sync(BaseModel.metadata.create_all)
    yield


@pytest_asyncio.fixture(scope="function")
async def db_session():
    async with async_test_session() as session:
        yield session


@pytest.fixture(scope="function")
def override_get_async_session(db_session):
    async def _override_get_async_session():
        yield db_session

    return _override_get_async_session


@pytest.fixture(scope="function")
def test_app(override_get_async_session):
    from src.configurations.database import get_async_session
    from src.main import app

    app.dependency_overrides[get_async_session] = override_get_async_session

    yield app

    app.dependency_overrides.clear()


@pytest_asyncio.fixture(scope="function")
async def async_client(test_app):
    transport = httpx.ASGITransport(app=test_app)
    async with httpx.AsyncClient(
        transport=transport,
        base_url="http://127.0.0.1:8000",
    ) as test_client:
        yield test_client


@pytest.fixture
def seller_data():
    return {
        "first_name": "Kirill",
        "last_name": "Koragin",
        "e_mail": "kirill@example.com",
        "password": "pass123",
    }


@pytest_asyncio.fixture
async def created_seller(db_session):
    seller = Seller(
        first_name="Kirill",
        last_name="Koragin",
        e_mail="kirill@example.com",
        password="pass123",
    )
    db_session.add(seller)
    await db_session.flush()

    return seller


@pytest_asyncio.fixture
async def auth_headers(async_client, created_seller):
    response = await async_client.post(
        "/api/v1/token/",
        json={
            "email": created_seller.e_mail,
            "password": created_seller.password,
        },
    )

    assert response.status_code == 200, response.text

    token = response.json()["access_token"]

    return {"Authorization": f"Bearer {token}"}