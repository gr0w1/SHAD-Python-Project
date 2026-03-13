from typing import Annotated

from fastapi import APIRouter, HTTPException, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from src.configurations.database import get_async_session
from src.services import SellerService
from src.configurations.security import make_jwt
from src.schemas.token import LoginIn

token_router = APIRouter(prefix="/token", tags=["token"])

DBSession = Annotated[AsyncSession, Depends(get_async_session)]

@token_router.post("/")
async def get_token(body: LoginIn, session: DBSession):
    seller = await SellerService(session).get_by_email(body.email)
    if not seller:
        raise HTTPException(status_code=401, detail='Invalid credentials')
    
    if seller.password != body.password:
        raise HTTPException(status_code=401, detail='Invalid credentials')
    
    token = make_jwt(str(seller.id))

    return {
        "access_token": token,
        "token_type": "bearer"
    }