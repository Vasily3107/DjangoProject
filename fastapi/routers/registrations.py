from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select

from db import DbSession
from models import Tournament, TournamentRead, TournamentCreate, TournamentUpdate, Registration, RegistrationRead, RegistrationCreate, RegistrationStatus
from dependencies import CurrentUser, is_admin
from datetime import datetime, timezone


router = APIRouter(prefix='/registrations', tags=['Registrations'])


@router.get('/me', response_model=list[RegistrationRead])
def get_registrations(db: DbSession, user: CurrentUser):
    res = select(Registration)
    res = res.where(Registration.user_id == user.id)
    return db.scalars(res).all()

@router.patch('/{id}/cancel', response_model=RegistrationRead)
def get_registrations(db: DbSession, user: CurrentUser, id: int):
    registration = db.get(Registration, id)
    if registration is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Registraction not found')
    if registration.user_id != user.id:
        raise HTTPException(status_code=status.HTTP_401_UNAUTHORIZED, detail='Not your registration')
    tournament = db.get(Tournament, registration.tournament_id)
    if tournament is None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail='Tournament not found')
    if tournament.starts_at < datetime.now(timezone.utc):
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='Tournament already started'
            )
    if registration.status == RegistrationStatus.CANCELLED:
        raise HTTPException(
            status_code=status.HTTP_409_CONFLICT,
            detail='You already have cancelled the registration'
            )
    registration.status = RegistrationStatus.CANCELLED
    tournament.free_slots += 1
    db.commit()
    db.refresh(registration)
    return registration
