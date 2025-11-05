from datetime import datetime
from typing import AsyncGenerator

from fastapi import Depends, HTTPException, Security, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError, jwt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.core.config import settings
from app.core.security import create_access_token, create_refresh_token
from app.db.session import get_session
from app.models.token import RefreshToken
from app.models.user import User
from app.schemas.auth import AuthenticatedUser, TokenPayload
from app.utils.tokens import hash_token

http_bearer = HTTPBearer(auto_error=False)


async def get_db() -> AsyncGenerator[AsyncSession, None]:
    async with get_session() as session:
        yield session


async def get_current_user(
    credentials: HTTPAuthorizationCredentials = Security(http_bearer),
    session: AsyncSession = Depends(get_db),
) -> User:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Not authenticated")
    token = credentials.credentials
    try:
        payload = jwt.decode(token, settings.secret_key, algorithms=[settings.algorithm])
        token_data = TokenPayload(**payload)
    except JWTError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token") from exc

    if token_data.sub is None or token_data.type != "access":
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token payload")

    user = await session.get(User, int(token_data.sub))
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")
    return user


async def get_auth_user(current_user: User = Depends(get_current_user)) -> AuthenticatedUser:
    return AuthenticatedUser(
        id=current_user.id,
        email=current_user.email,
        username=current_user.username,
        issued_at=datetime.utcnow(),
    )


async def revoke_refresh_token(session: AsyncSession, refresh_token: str) -> None:
    hashed = hash_token(refresh_token)
    result = await session.execute(select(RefreshToken).where(RefreshToken.token_hash == hashed))
    stored = result.scalars().first()
    if stored:
        stored.revoked = True
        stored.revoked_at = datetime.utcnow()
        await session.flush()


async def validate_refresh_token(session: AsyncSession, refresh_token: str, user_id: int) -> RefreshToken:
    hashed = hash_token(refresh_token)
    result = await session.execute(
        select(RefreshToken).where(RefreshToken.token_hash == hashed, RefreshToken.user_id == user_id)
    )
    stored = result.scalars().first()
    if not stored or stored.revoked:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Refresh token revoked")
    return stored


async def rotate_refresh_token(session: AsyncSession, refresh_token: str, user: User) -> str:
    await revoke_refresh_token(session, refresh_token)
    new_refresh = create_refresh_token(subject=user.id)
    return new_refresh
