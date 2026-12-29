from contextlib import asynccontextmanager

from fastapi import FastAPI, HTTPException
from sqlalchemy import text

from app.db.database import Base, engine
from app.db import models
from app.api.routes import router as products_router


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Initialize database tables when the application starts
    Base.metadata.create_all(bind=engine)
    yield
    # Cleanup can be added here when required


app = FastAPI(
    title="CloudStore API",
    description="Cloud-native application for DevOps CI/CD project",
    version="1.0.0",
    lifespan=lifespan,
)


@app.get("/")
def root():
    return {
        "message": "Welcome to CloudStore API",
        "status": "running",
    }


@app.get("/health")
def health_check():
    return {
        "status": "healthy",
        "service": "cloudstore-backend",
    }


@app.get("/ready")
def readiness_check():
    try:
        with engine.connect() as connection:
            connection.execute(text("SELECT 1"))

        return {
            "status": "ready",
            "service": "cloudstore-backend",
            "database": "connected",
        }

    except Exception:
        raise HTTPException(
            status_code=503,
            detail={
                "status": "not_ready",
                "service": "cloudstore-backend",
                "database": "disconnected",
            },
        )


app.include_router(products_router)
