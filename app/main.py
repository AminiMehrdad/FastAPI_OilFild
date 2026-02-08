# main.py
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager

from app.database import engine
from app.models import Base
from app.routers import upload, wells

@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    Base.metadata.create_all(bind=engine)
    yield
    # Shutdown
    pass

app = FastAPI(
    title="Oil & Gas Wells Management System",
    description="سیستم مدیریت داده‌های چاه‌های نفت و گاز",
    version="1.0.0",
    lifespan=lifespan
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(upload.router)
app.include_router(wells.router)

@app.get("/")
def root():
    return {
        "message": "سیستم مدیریت چاه‌های نفت و گاز",
        "version": "1.0.0",
        "docs": "/docs"
    }
