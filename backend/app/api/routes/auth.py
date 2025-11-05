from fastapi import APIRouter, Depends, HTTPException, status
from jose import JWTError, jwt
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from app.api import deps
from app.core.config import settings
from app.core.security import create_access_token, create_refresh_token, get_password_hash, verify_password
from app.models.token import RefreshToken
from app.models.user import User
from app.schemas.auth import AuthenticatedUser, LoginRequest, LogoutRequest, RefreshRequest, Token
from app.schemas.user import UserCreate, UserRead
from app.utils.tokens import hash_token

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=UserRead, status_code=status.HTTP_201_CREATED)
async def register(user_in: UserCreate, session: AsyncSession = Depends(deps.get_db)) -> UserRead:
    email_exists = await session.execute(select(User).where(User.email == user_in.email))
    if email_exists.scalars().first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Email already registered")

    username_exists = await session.execute(select(User).where(User.username == user_in.username))
    if username_exists.scalars().first():
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Username already taken")

    user = User(
        email=user_in.email,
        username=user_in.username,
        hashed_password=get_password_hash(user_in.password),
        preferences=user_in.preferences,
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return UserRead.model_validate(user)


@router.post("/login", response_model=Token)
async def login(login_in: LoginRequest, session: AsyncSession = Depends(deps.get_db)) -> Token:
    result = await session.execute(select(User).where(User.email == login_in.email))
    user = result.scalars().first()
    if not user or not verify_password(login_in.password, user.hashed_password):
        raise HTTPException(status_code=status.HTTP_400_BAD_REQUEST, detail="Incorrect email or password")

    access_token = create_access_token(subject=user.id)
    refresh_token = create_refresh_token(subject=user.id)
    token_hash = hash_token(refresh_token)
    session.add(RefreshToken(token_hash=token_hash, user_id=user.id))
    await session.commit()

    return Token(access_token=access_token, refresh_token=refresh_token)


@router.post("/refresh", response_model=Token)
async def refresh_token(data: RefreshRequest, session: AsyncSession = Depends(deps.get_db)) -> Token:
    refresh_token = data.refresh_token
    try:
        payload = jwt.decode(refresh_token, settings.secret_key, algorithms=[settings.algorithm])
    except JWTError as exc:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid refresh token") from exc

    token_type = payload.get("type")
    sub = payload.get("sub")
    if token_type != "refresh" or sub is None:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="Invalid token")

    user = await session.get(User, int(sub))
    if not user:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail="User not found")

    await deps.validate_refresh_token(session, refresh_token, user.id)

    new_access = create_access_token(subject=user.id)
    new_refresh = create_refresh_token(subject=user.id)
    session.add(RefreshToken(token_hash=hash_token(new_refresh), user_id=user.id))
    await deps.revoke_refresh_token(session, refresh_token)
    await session.commit()

    return Token(access_token=new_access, refresh_token=new_refresh)


@router.post("/logout", status_code=status.HTTP_204_NO_CONTENT)
async def logout(
    data: LogoutRequest,
    session: AsyncSession = Depends(deps.get_db),
    current_user: AuthenticatedUser = Depends(deps.get_auth_user),
) -> None:
    await deps.validate_refresh_token(session, data.refresh_token, current_user.id)
    await deps.revoke_refresh_token(session, data.refresh_token)
    await session.commit()


@router.get("/me", response_model=AuthenticatedUser)
async def read_current_user(current_user: AuthenticatedUser = Depends(deps.get_auth_user)) -> AuthenticatedUser:
    return current_user
