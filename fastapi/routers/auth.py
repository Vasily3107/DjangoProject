from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy import or_, select

from db import DbSession
from models import User, UserCreate, UserRead, Token, Role
from security import create_access_token, hash_password, verify_password
from dependencies import CurrentUser

router = APIRouter(prefix='/auth', tags=['Auth'])


@router.post('/register', response_model=UserRead, status_code=status.HTTP_201_CREATED)
def register(db: DbSession, data: UserCreate):
    existing_user = db.scalar(
        select(User).where(
            or_(User.username == data.username, User.email == data.email)
        )
    )

    if existing_user:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Username or email already exists',
        )

    any_user = db.scalar(select(User))

    user = User(
        username=data.username,
        email=data.email,
        password_hash=hash_password(data.password),
        role=(Role.ADMIN if (not any_user) else Role.USER)
    )

    db.add(user)
    db.commit()
    db.refresh(user)

    return user


@router.post('/login', response_model=Token)
def login(
    form_data: Annotated[OAuth2PasswordRequestForm, Depends()],
    db: DbSession,
):
    user = db.scalar(select(User).where(User.username == form_data.username))

    if user is None or not verify_password(form_data.password, user.password_hash):
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail='Incorrect username or password',
            headers={'WWW-Authenticate': 'Bearer'},
        )

    token = create_access_token(user_id=str(user.id))
    return Token(access_token=token, token_type='bearer')

@router.get('/me', response_model=UserRead)
def me(current_user: CurrentUser):
    return current_user