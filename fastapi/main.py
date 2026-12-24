from fastapi import FastAPI
from contextlib import asynccontextmanager

from db import engine
from models import Table

from routers.auth import router as auth_router
from routers.tournaments import router as tournaments_router
from routers.registrations import router as registrations_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    Table.metadata.create_all(bind=engine)
    yield

app = FastAPI(
    title='Tournament API',
    version='1.0.0',
    lifespan=lifespan,
)

app.include_router(auth_router)
app.include_router(tournaments_router)
app.include_router(registrations_router)
