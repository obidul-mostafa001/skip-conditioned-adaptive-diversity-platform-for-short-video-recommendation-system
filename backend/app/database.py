from app.supa import isolate
from fastapi import Request
from sqlalchemy import create_engine
from sqlalchemy.orm import declarative_base, sessionmaker
from app.config import get_settings

settings = get_settings()

connect_args = {"check_same_thread": False} if settings.DATABASE_URL.startswith("sqlite") else {}

engine = create_engine(
    settings.DATABASE_URL,
    connect_args=connect_args,
    pool_pre_ping=True,
    **({"pool_size":3,"max_overflow":2,"pool_recycle":600,"pool_timeout":20} if settings.SUPABASE_PROJECT_URL else {}),
)
isolate(engine,settings)
SessionLocal = sessionmaker(autocommit=False, autoflush=False, bind=engine)
Base = declarative_base()


def get_db(request: Request):
    db = SessionLocal()
    try:
        if engine.dialect.name=="postgresql" and request.url.path.startswith(("/api/recommendations","/api/researcher")):
            db.connection(execution_options={"isolation_level":"REPEATABLE READ"})
        yield db
    finally:
        db.close()
