from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.application.auth_service import AuthService
from app.infrastructure.database import Base, SessionLocal, engine
from app.infrastructure.seed import seed_demo_data
from app.routers import (
    admin,
    attendance,
    auth,
    documents,
    employees,
    leaves,
    payroll,
    recruitment,
    reports,
)


@asynccontextmanager
async def lifespan(_: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        AuthService(db).ensure_default_roles()
        seed_demo_data(db)
    finally:
        db.close()
    yield


app = FastAPI(title="HRM System API", version="1.0.0", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://localhost:8080"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(admin.router)
app.include_router(employees.router)
app.include_router(attendance.router)
app.include_router(recruitment.router)
app.include_router(leaves.router)
app.include_router(documents.router)
app.include_router(payroll.router)
app.include_router(reports.router)


@app.get("/health", tags=["System"])
def health():
    return {"status": "ok"}
