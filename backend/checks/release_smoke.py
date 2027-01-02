"""Isolated PostgreSQL service exercise. Simulated CDN origin only."""
import os,secrets,logging
from sqlalchemy.engine import make_url
from fastapi.testclient import TestClient
from app.config import get_settings
from app.release import receipt
from app.starter import install
from app.main import app
from app.database import SessionLocal
from app.models.user import User
from app.models.video import Video
s=get_settings()
if os.getenv('DISPOSABLE_DB')!='yes' or make_url(s.DATABASE_URL).host!='127.0.0.1' or s.PRODUCTION:
    raise SystemExit("Only an empty disposable PostgreSQL cluster is supported")
with SessionLocal() as db:
    assert db.query(User).count()==0 and db.query(Video).count()==0
s.PRODUCTION=True
s.MEDIA_BASE="https://cdn.example.org/media"
s.JWT_SECRET_KEY=secrets.token_hex(48)
s.CORS_ORIGINS="https://skip-conditioned-adaptive-diversity.vercel.app"
s.CDN_RECEIPT=receipt(s)
logging.disable(logging.INFO)
install()
install()
with TestClient(app) as c:
    assert c.get('/ready').json()['assets']==1000
    rows=sum((c.get('/api/videos',params=dict(offset=o,limit=500)).json() for o in (0,500)),[])
    assert all(x["video_url"].startswith(s.MEDIA_BASE) and x["media_credit"] for x in rows)
    assert all(x['portrait_url'].startswith(s.MEDIA_BASE+'/portrait/') for x in rows if x['portrait_url'])
    r=c.post('/api/auth/register',json=dict(username="synthetic",email="synthetic@example.org",password=secrets.token_hex(20)))
    assert r.status_code==201,r.text
    c.headers["Authorization"]="Bearer "+r.json()["access_token"]
    assert c.post('/api/interactions',json=dict(video_id=1,event_type="next")).status_code==403
    assert c.post('/api/library',json=dict(action="consent",enabled=True)).is_success
    assert c.post('/api/interactions',json=dict(video_id=1,event_type="next",client_event_id="once",playing_time_ms=800)).status_code==201
    assert c.get('/api/ops').status_code==403
    assert c.get('/api/recommendations').json()['candidate_pool_size']==500
    print("Disposable PostgreSQL installation and app checks passed, simulated CDN only")
