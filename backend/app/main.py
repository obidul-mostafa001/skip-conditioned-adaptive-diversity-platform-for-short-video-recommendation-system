from contextlib import asynccontextmanager
import logging
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.api import auth, interactions, recommendations, researcher, users, videos
from app.config import get_settings
from app.database import Base, SessionLocal, engine
from app.services.seed_service import seed_demo_videos

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)
settings = get_settings()


@asynccontextmanager
async def lifespan(_app: FastAPI):
    Base.metadata.create_all(bind=engine)
    db = SessionLocal()
    try:
        inserted = seed_demo_videos(db) if settings.SEED_DEMO else 0
        if inserted:
            logger.info("Seeded %d demonstration videos into catalog.", inserted)
    finally:
        db.close()
    yield


app = FastAPI(
    title=settings.APP_NAME,
    version=settings.ALGORITHM_VERSION,
    description=(
        "Research-driven adaptive short-video recommendation platform implementing "
        "Skip-Conditioned Adaptive Diversity Control with Category-Overlap-Penalty Reranking."
    ),
    lifespan=lifespan,
)

app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origin_list,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

app.include_router(auth.router)
app.include_router(users.router)
app.include_router(videos.router)
app.include_router(interactions.router)
app.include_router(recommendations.router)
app.include_router(researcher.router)


@app.get("/health", tags=["Health"])
def health_check():
    return {
        "status": "ok",
        "algorithm_version": settings.ALGORITHM_VERSION,
        "default_controller": settings.DEFAULT_CONTROLLER,
    }
