from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from .database.connection import engine, Base
from .database.config import get_settings
from .api import auth, files, folders, dashboard

settings = get_settings()

# Create database tables
Base.metadata.create_all(bind=engine)

app = FastAPI(
    title="CloudVault API",
    description="A personal cloud storage web application",
    version="1.0.0"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=[settings.frontend_url],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include routers
app.include_router(auth.router)
app.include_router(files.router)
app.include_router(folders.router)
app.include_router(dashboard.router)


@app.get("/")
def root():
    return {"message": "CloudVault API is running"}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
