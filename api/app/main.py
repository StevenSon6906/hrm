from contextlib import asynccontextmanager
from fastapi import FastAPI
from app.application.auth_service import AuthService
from app.infrastructure.database import Base, SessionLocal, engine
from app.routers import admin, auth


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        AuthService(db).ensure_default_roles()
    finally:
        db.close()
    yield


app = FastAPI(title="HRM System API", version="1.0.0", lifespan=lifespan)

app.include_router(auth.router)
app.include_router(admin.router)


@app.get("/health", tags=["System"])
def health():
    return {"status": "ok"}
