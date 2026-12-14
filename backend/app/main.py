from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from sqlalchemy import select
from .config import settings
from .database import Base, engine, SessionLocal
from .routers import auth, workspace
from .models import Department

DEFAULT_DEPARTMENTS = [
    ("Удирдлага", "Байгууллагын стратеги, зохицуулалт"),
    ("Маркетинг", "Маркетинг, контент, SEO/AEO"),
    ("Борлуулалт", "Харилцагч, санал, борлуулалт"),
    ("Бүтээлч", "Брэнд, график дизайн, арт дирекшн"),
    ("Технологи", "Веб хөгжүүлэлт, IT, автоматжуулалт"),
    ("Санхүү", "Төсөв, тооцоо, санхүүгийн хяналт"),
    ("Үйл ажиллагаа", "Дотоод үйл ажиллагаа, чанарын хяналт"),
]

@asynccontextmanager
async def lifespan(_: FastAPI):
    if settings.app_env == "development":
        Base.metadata.create_all(bind=engine)
        with SessionLocal() as db:
            for name, description in DEFAULT_DEPARTMENTS:
                if db.scalar(select(Department).where(Department.name == name)) is None:
                    db.add(Department(name=name, description=description))
            db.commit()
    yield

app = FastAPI(
    title="ED AI Organization API",
    version="1.0.0-phase1",
    description="ED AI Organization — Phase 1 organization and task foundation.",
    docs_url="/docs" if settings.app_env != "production" else None,
    redoc_url=None,
    lifespan=lifespan,
)
app.add_middleware(
    CORSMiddleware,
    allow_origins=[origin.strip() for origin in settings.frontend_origin.split(",") if origin.strip()],
    allow_credentials=True,
    allow_methods=["GET", "POST", "PATCH", "DELETE", "OPTIONS"],
    allow_headers=["Content-Type", "Authorization"],
)
app.include_router(auth.router)
app.include_router(workspace.router)

@app.get("/health", tags=["system"])
def health():
    return {"status": "ok", "service": "ed-ai-organization-api", "version": "1.0.0-phase1"}
