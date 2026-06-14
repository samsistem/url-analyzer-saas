from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from contextlib import asynccontextmanager
from app.config import get_settings
from app.services.redis_cache import redis_cache
from app.api.middleware.logging import logging_middleware
from app.api.middleware.rate_limit import rate_limit_middleware
from app.api.routes import auth, urls, history, stats, admin, health
from app.utils.logger import get_logger

settings = get_settings()
logger = get_logger(__name__)


@asynccontextmanager
async def lifespan(app: FastAPI):
    # Startup
    logger.info("Starting up application...")
    try:
        await redis_cache.connect()
    except Exception as e:
        logger.warning(f"Redis connection failed: {str(e)}")

    yield

    # Shutdown
    logger.info("Shutting down application...")
    await redis_cache.disconnect()


app = FastAPI(
    title="URL Analyzer SaaS",
    description="Advanced URL redirection and analysis platform",
    version="1.0.0",
    lifespan=lifespan
)

# CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.origins_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Custom middleware
app.middleware("http")(logging_middleware)
app.middleware("http")(rate_limit_middleware)

# Routes
app.include_router(health.router)
app.include_router(auth.router)
app.include_router(urls.router)
app.include_router(history.router)
app.include_router(stats.router)
app.include_router(admin.router)


@app.get("/")
async def root():
    return {
        "name": "URL Analyzer SaaS API",
        "version": "1.0.0",
        "docs": "/docs",
        "health": "/health"
    }


if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "app.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug
    )
