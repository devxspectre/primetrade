from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from datetime import datetime
from database.model import init_db
from routes import admin_router, user_router, auth_router
from utils.redis_service import redis_service
from utils.logger import logger


@asynccontextmanager
async def lifespan(app: FastAPI):
    logger.setup()
    logger.info("Starting PrimeTrade API")
    await redis_service.connect()
    await init_db()
    logger.info("Database initialized")
    yield
    await redis_service.disconnect()
    logger.info("Shutting down PrimeTrade API")


app = FastAPI(
    title="PrimeTrade API",
    description="Scalable REST API with Authentication & Role-Based Access",
    version="1.0.0",
    docs_url="/docs",
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth_router, prefix="/api/v1")
app.include_router(user_router, prefix="/api/v1")
app.include_router(admin_router, prefix="/api/v1")


@app.get("/")
def read_root():
    return {"message": "Server running healthy", "timestamp": datetime.now()}


@app.get("/health")
def health_check():
    return {"status": "healthy"}
