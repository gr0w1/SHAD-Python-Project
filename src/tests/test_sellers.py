import pytest
from sqlalchemy import select

from src.models.sellers import Seller
from src.models.books import Book


@pytest.mark.asyncio
async def test_create_seller(async_client, seller_data):
    response = await async_client.post("/api/v1/seller/", json=seller_data)

    assert response.status_code == 201

    data = response.json()
    seller_id = data.pop("id")

    assert isinstance(seller_id, int)
    assert data == {
        "first_name": seller_data["first_name"],
        "last_name": seller_data["last_name"],
        "e_mail": seller_data["e_mail"],
    }
    assert "password" not in response.json()


@pytest.mark.asyncio
async def test_get_all_sellers(async_client, db_session):
    seller_1 = Seller(
        first_name="Ivan",
        last_name="Ivanov",
        e_mail="ivan@example.com",
        password="pass123",
    )
    seller_2 = Seller(
        first_name="Petr",
        last_name="Petrov",
        e_mail="petr@example.com",
        password="pass456",
    )

    db_session.add_all([seller_1, seller_2])
    await db_session.flush()

    response = await async_client.get("/api/v1/seller/")

    assert response.status_code == 200
    assert response.json() == {
        "sellers": [
            {
                "id": seller_1.id,
                "first_name": "Ivan",
                "last_name": "Ivanov",
                "e_mail": "ivan@example.com",
            },
            {
                "id": seller_2.id,
                "first_name": "Petr",
                "last_name": "Petrov",
                "e_mail": "petr@example.com",
            },
        ]
    }


@pytest.mark.asyncio
async def test_get_single_seller(async_client, created_seller, auth_headers):
    response = await async_client.get(
        f"/api/v1/seller/{created_seller.id}",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json() == {
        "id": created_seller.id,
        "first_name": created_seller.first_name,
        "last_name": created_seller.last_name,
        "e_mail": created_seller.e_mail,
        "books": [],
    }


@pytest.mark.asyncio
async def test_get_single_seller_with_wrong_id(async_client, auth_headers):
    response = await async_client.get("/api/v1/seller/999", headers=auth_headers)

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_update_seller(async_client, db_session, created_seller):
    seller_id = created_seller.id

    response = await async_client.put(
        f"/api/v1/seller/{seller_id}",
        json={
            "first_name": "Updated",
            "last_name": "Seller",
            "e_mail": "updated@example.com",
        },
    )

    assert response.status_code == 200
    assert response.json() == {
        "id": seller_id,
        "first_name": "Updated",
        "last_name": "Seller",
        "e_mail": "updated@example.com",
    }

    db_session.expire_all()
    updated_seller = await db_session.get(Seller, seller_id)

    assert updated_seller is not None
    assert updated_seller.first_name == "Updated"
    assert updated_seller.last_name == "Seller"
    assert updated_seller.e_mail == "updated@example.com"


@pytest.mark.asyncio
async def test_update_seller_with_wrong_id(async_client):
    response = await async_client.put(
        "/api/v1/seller/999",
        json={
            "first_name": "Updated",
            "last_name": "Seller",
            "e_mail": "updated@example.com",
        },
    )

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_delete_seller(async_client, db_session, created_seller):
    seller_id = created_seller.id

    response = await async_client.delete(f"/api/v1/seller/{seller_id}")

    assert response.status_code == 204

    db_session.expire_all()
    deleted_seller = await db_session.get(Seller, seller_id)

    assert deleted_seller is None


@pytest.mark.asyncio
async def test_delete_seller_with_wrong_id(async_client):
    response = await async_client.delete("/api/v1/seller/999")

    assert response.status_code == 404


@pytest.mark.asyncio
async def test_password_not_returned_in_sellers_list(async_client, created_seller):
    response = await async_client.get("/api/v1/seller/")

    assert response.status_code == 200

    sellers = response.json()["sellers"]
    assert "password" not in sellers[0]


@pytest.mark.asyncio
async def test_password_not_returned_in_single_seller(async_client, created_seller, auth_headers):
    response = await async_client.get(
        f"/api/v1/seller/{created_seller.id}",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert "password" not in response.json()


@pytest.mark.asyncio
async def test_get_single_seller_with_books(async_client, db_session, created_seller, auth_headers):
    book_1 = Book(
        title="Book One",
        author="Author One",
        year=2020,
        pages=100,
        seller_id=created_seller.id,
    )
    book_2 = Book(
        title="Book Two",
        author="Author Two",
        year=2021,
        pages=200,
        seller_id=created_seller.id,
    )

    db_session.add_all([book_1, book_2])
    await db_session.flush()

    response = await async_client.get(
        f"/api/v1/seller/{created_seller.id}",
        headers=auth_headers,
    )

    assert response.status_code == 200
    assert response.json() == {
        "id": created_seller.id,
        "first_name": created_seller.first_name,
        "last_name": created_seller.last_name,
        "e_mail": created_seller.e_mail,
        "books": [
            {
                "id": book_1.id,
                "title": "Book One",
                "author": "Author One",
                "year": 2020,
                "pages": 100,
                "seller_id": created_seller.id,
            },
            {
                "id": book_2.id,
                "title": "Book Two",
                "author": "Author Two",
                "year": 2021,
                "pages": 200,
                "seller_id": created_seller.id,
            },
        ],
    }