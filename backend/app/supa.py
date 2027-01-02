"""Drift-specific Supabase settings. No API keys in the web app."""
import re
from sqlalchemy.engine import URL
from sqlalchemy import event

BUCKET = "drift-media"

def project(value):
    value=value.strip().removeprefix("https://").rstrip("/").removesuffix(".supabase.co")
    if not re.fullmatch(r"[a-z0-9]{20}",value):
        raise ValueError("Copy the Project URL from Supabase")
    return value

def public(ref):
    return f"https://{project(ref)}.supabase.co/storage/v1/object/public/{BUCKET}/media"

def configure(s):
    if not s.SUPABASE_PROJECT_URL:
        return s
    ref=project(s.SUPABASE_PROJECT_URL)
    host=s.SUPABASE_POOLER_HOST.strip().lower()
    if not re.fullmatch(r"[a-z0-9-]+\.pooler\.supabase\.com",host) or not s.SUPABASE_DB_PASSWORD:
        raise ValueError("Set the Session pooler hostname and database password")
    s.DATABASE_URL=URL.create("postgresql+psycopg2",username="postgres."+ref,
        password=s.SUPABASE_DB_PASSWORD,host=host,port=5432,database="postgres",
        query={"sslmode":"require","connect_timeout":"15"}).render_as_string(hide_password=False)
    s.MEDIA_BASE=public(ref)
    s.PRIVATE_SCHEMA=True
    return s

def isolate(engine,settings):
    if not settings.PRIVATE_SCHEMA:
        return
    if engine.dialect.name!="postgresql":
        raise RuntimeError("drift schema needs PostgreSQL")
    @event.listens_for(engine,"connect",insert=True)
    def private_search_path(conn,_record):
        previous=conn.autocommit
        conn.autocommit=True
        try:
            with conn.cursor() as cur:
                cur.execute("SET search_path TO drift")
                cur.execute("SELECT current_schema()")
                if cur.fetchone()[0]!="drift":
                    raise RuntimeError("Run the drift schema setup before deployment")
        finally:
            conn.autocommit=previous
