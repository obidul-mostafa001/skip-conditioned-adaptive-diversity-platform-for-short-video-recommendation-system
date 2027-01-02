import hashlib
from pathlib import Path
from urllib.parse import urlparse

def receipt(config):
    root=Path(__file__).resolve().parents[1]/"starter"
    return hashlib.sha256((root/'index.json').read_bytes().replace(b"\r\n",b"\n")+(root/'portrait.json').read_bytes().replace(b"\r\n",b"\n")+config.MEDIA_BASE.rstrip('/').encode()).hexdigest()

def validate(s):
    if not s.PRODUCTION:
        return
    if (s.SEED_DEMO or len(s.JWT_SECRET_KEY)<48 or s.JWT_SECRET_KEY.startswith("dev-only")
        or not s.DATABASE_URL.startswith(("postgresql://","postgresql+psycopg2://"))
        or not s.MEDIA_BASE.startswith("https://") or not s.cors_origin_list
        or any(not u.startswith("https://") or "*" in u for u in s.cors_origin_list)
        or (not s.SUPABASE_PROJECT_URL and urlparse(s.MEDIA_BASE).path.rstrip("/")!="/media")
        or s.CDN_RECEIPT!=receipt(s)):
        raise RuntimeError("Missing production settings or verified CDN receipt")
