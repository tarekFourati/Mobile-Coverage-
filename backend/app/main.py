from contextlib import asynccontextmanager

from fastapi import FastAPI

from app.api.routes import coverage
from app.services.coverage import coverage_service


@asynccontextmanager
async def lifespan(_: FastAPI):
    coverage_service.load_towers()
    yield


app = FastAPI(
    title="Mobile Coverage API",
    description="API for checking mobile coverage on french territory",
    version="0.1.0",
    lifespan=lifespan
)

app.include_router(coverage.router)
