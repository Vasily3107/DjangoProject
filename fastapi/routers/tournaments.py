from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select

from db import DbSession
from models import Tournament, TournamentRead, TournamentCreate, TournamentUpdate, Registration, RegistrationRead, RegistrationCreate, RegistrationStatus
from dependencies import CurrentUser, is_admin
from datetime import datetime, timezone


router = APIRouter(prefix='/tournaments', tags=['Tournaments'])


@router.get('/', response_model=list[TournamentRead])
def get_tournaments(db: DbSession):
    res = select(Tournament)
    return db.scalars(res).all()

@router.get('/{id}', response_model=TournamentRead)
def get_tournament(db: DbSession, id: int):
    res = db.get(Tournament, id)
    if res is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    return res

@router.post('/', response_model=TournamentRead)
def create_tournament(db: DbSession, user: CurrentUser, data: TournamentCreate):
    is_admin(user)
    if data.starts_at < datetime.now():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Can\'t start the tournament in the past'
            )
    if data.capacity < 2:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Can\'t start the tournament with capacity less than 2 users'
            )
    tournament = Tournament(**data.model_dump(), free_slots=data.capacity)
    db.add(tournament)
    db.commit()
    db.refresh(tournament)
    return tournament

@router.put('/{id}', response_model=TournamentRead)
def update_tournament(db: DbSession, user: CurrentUser, data: TournamentUpdate, id: int):
    is_admin(user)
    if (tournament := db.get(Tournament, id)) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    if data.starts_at is not None and data.starts_at < datetime.now():
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Date is in the past'
            )
    if (data.capacity is not None) and (data.capacity < 2):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Capacity must greater or equal to 2'
            )
    active_registrations = tournament.capacity - tournament.free_slots
    if (data.capacity is not None) and (data.capacity < active_registrations):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail=f'Capacity is less than the number of active registrations: {active_registrations} active'
            )
    update = data.model_dump(exclude_unset=True)
    if data.capacity is not None:
        update['free_slots'] = data.capacity - active_registrations
    for k, v in update.items(): setattr(tournament, k, v)
    db.commit()
    db.refresh(tournament)
    return tournament

@router.delete('/{id}', status_code=status.HTTP_204_NO_CONTENT)
def delete_tournament(db: DbSession, user: CurrentUser, id: int):
    is_admin(user)
    if (tournament := db.get(Tournament, id)) is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    db.delete_all(db.scalars(select(Registration).where(Registration.tournament_id == id)).all())
    db.delete(tournament)
    db.commit()

@router.post('/{id}/registration', response_model=RegistrationRead, status_code=status.HTTP_201_CREATED)
def register_to_tournament(db: DbSession, user: CurrentUser, id: int):
    tournament = db.get(Tournament, id)
    registration = select(Registration).where(Registration.user_id == user.id).where(Registration.tournament_id == id).where(Registration.status == RegistrationStatus.ACTIVE)
    registration = db.scalar(registration)
    if tournament is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND)
    if tournament.starts_at < datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Tournament already started'
            )
    if registration is not None:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='You already have registered'
            )
    if tournament.free_slots == 0:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='The tournament is full'
            )
    new_registration = Registration(
        user_id=user.id,
        tournament_id=id
        )
    db.add(new_registration)
    tournament.free_slots -= 1
    db.commit()
    db.refresh(new_registration)
    return new_registration
