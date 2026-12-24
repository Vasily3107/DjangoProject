from pydantic import BaseModel, ConfigDict, Field
from sqlalchemy import Boolean, Integer, Float, String, create_engine, select, ForeignKey, DateTime
from sqlalchemy.orm import DeclarativeBase, Mapped, Session, mapped_column, sessionmaker
from datetime import datetime, timezone
from enum import Enum



class Token(BaseModel):
    access_token: str
    token_type: str



class Table(DeclarativeBase): ...

class Role(Enum):
    USER = 'USER'
    ADMIN = 'ADMIN'

class User(Table):
    __tablename__ = 'Users'

    id: Mapped[int] = mapped_column(primary_key=True)
    username: Mapped[str] = mapped_column(String(100), index=True, unique=True)
    email: Mapped[str] = mapped_column(String(100), index=True, unique=True)
    password_hash: Mapped[str] = mapped_column(String(100), index=True)
    role: Mapped[Role] = mapped_column(default=Role.USER)

class UserRead(BaseModel):
    id: int
    username: str
    email: str
    role: Role
    
    model_config = ConfigDict(from_attributes=True)

class UserCreate(BaseModel):
    username: str = Field(min_length=2, max_length=100)
    email: str = Field(min_length=2, max_length=100)
    password: str = Field(min_length=2, max_length=100)

class UserUpdate(BaseModel):
    username: str | None = Field(min_length=2, max_length=100, default=None)
    email: str | None = Field(min_length=2, max_length=100, default=None)
    password_hash: str | None = Field(min_length=2, max_length=100, default=None)
    role: Role | None = Field(default=None)



class Tournament(Table):
    __tablename__ = 'Tournaments'

    id: Mapped[int] = mapped_column(primary_key=True)
    title: Mapped[str] = mapped_column(String(100), index=True)
    game: Mapped[str] = mapped_column(String(100), index=True)
    description: Mapped[str] = mapped_column(String(1000), index=True)
    capacity: Mapped[int] = mapped_column(Integer)
    free_slots: Mapped[int] = mapped_column(Integer, default=0)
    starts_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

class TournamentRead(BaseModel):
    id: int
    title: str
    game: str
    description: str
    capacity: int
    free_slots: int
    starts_at: datetime

    model_config = ConfigDict(from_attributes=True)

class TournamentCreate(BaseModel):
    title: str = Field(min_length=2, max_length=100)
    game: str = Field(min_length=2, max_length=100)
    description: str = Field(min_length=2, max_length=1000)
    capacity: int = Field(ge=0)
    starts_at: datetime = Field()

class TournamentUpdate(BaseModel):
    title: str | None = Field(min_length=2, max_length=100, default=None)
    game: str | None = Field(min_length=2, max_length=100, default=None)
    description: str | None = Field(min_length=2, max_length=1000, default=None)
    capacity: int | None = Field(ge=0, default=None)
    starts_at: datetime | None = Field(default=None)



class RegistrationStatus(Enum):
    ACTIVE = 'ACTIVE'
    CANCELLED = 'CANCELLED'

class Registration(Table):
    __tablename__ = 'Registrations'

    id: Mapped[int] = mapped_column(primary_key=True)
    user_id: Mapped[int] = mapped_column(ForeignKey('Users.id'))
    tournament_id: Mapped[int] = mapped_column(ForeignKey('Tournaments.id'))
    status: Mapped[RegistrationStatus] = mapped_column(default=RegistrationStatus.ACTIVE)
    created_at: Mapped[datetime] = mapped_column(DateTime(timezone=True), default=lambda: datetime.now(timezone.utc))

class RegistrationRead(BaseModel):
    id: int
    user_id: int
    tournament_id: int
    status: RegistrationStatus
    created_at: datetime

    model_config = ConfigDict(from_attributes=True)

class RegistrationCreate(BaseModel):
    user_id: int = Field()
    tournament_id: int = Field()

class RegistrationUpdate(BaseModel):
    status: RegistrationStatus = Field()
