import pytest


@pytest.mark.asyncio
async def test_get_token_success(async_client, created_seller):
    response = await async_client.post(
        "/api/v1/token/",
        json={
            "email": created_seller.e_mail,
            "password": created_seller.password,
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert "access_token" in data
    assert isinstance(data["access_token"], str)
    assert len(data["access_token"]) > 0

    assert data["token_type"] == "bearer"


@pytest.mark.asyncio
async def test_get_token_with_wrong_password(async_client, created_seller):
    response = await async_client.post(
        "/api/v1/token/",
        json={
            "email": created_seller.e_mail,
            "password": "wrong_password",
        },
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid credentials"}


@pytest.mark.asyncio
async def test_get_token_with_wrong_email(async_client):
    response = await async_client.post(
        "/api/v1/token/",
        json={
            "email": "unknown@example.com",
            "password": "pass123",
        },
    )

    assert response.status_code == 401
    assert response.json() == {"detail": "Invalid credentials"}


@pytest.mark.asyncio
async def test_get_token_without_password(async_client):
    response = await async_client.post(
        "/api/v1/token/",
        json={
            "email": "kirill@example.com",
        },
    )

    assert response.status_code == 422