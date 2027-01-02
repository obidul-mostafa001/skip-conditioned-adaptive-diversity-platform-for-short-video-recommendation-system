import tempfile,os,secrets
from fastapi.testclient import TestClient
with tempfile.TemporaryDirectory() as tmp:
    os.environ.update(DATABASE_URL=f"sqlite:///{tmp}/app.db",MEDIA_ROOT=tmp+"/assets",
                      PRODUCTION="false",SEED_DEMO="false",ADMIN_USER_ID="0",REQUIRE_CONSENT="true")
    from app.main import app,settings
    from app.release import receipt,validate
    from app.config import Settings
    with TestClient(app) as c:
        assert c.get('/ready').status_code==503
        assert c.get('/api/ops').status_code==401
        resp=c.post('/api/auth/register',json={'password':'fake-only'})
        assert resp.status_code==422 and 'fake-only' not in resp.text
        assert c.get('/api/auth/me',headers={'Authorization':'Bearer invalid'}).status_code==401
        assert c.get('/health').headers["x-content-type-options"]=="nosniff"
        assert c.get('/api/videos').headers["cache-control"]=="no-store"
        assert c.options('/api/videos',headers={'Origin':'https://other.example.org','Access-Control-Request-Method':'GET'}).status_code==400
        settings.PRODUCTION=True
        for i in range(12):
            assert c.post('/api/auth/register',json=dict(username='dummy',email='dummy@example.org',password='short12')).status_code==422
        assert c.post('/api/auth/login',json={'email':'dummy@example.org','password':'abcdefgh'}).status_code==429
    try:validate(settings)
    except RuntimeError:pass
    else:raise ValueError("Unsafe config accepted")
    cfg=Settings(PRODUCTION=True,MEDIA_BASE='https://cdn.example.org/media',DATABASE_URL='postgresql://localhost/sample',
        JWT_SECRET_KEY=secrets.token_hex(48),CORS_ORIGINS='https://skip-conditioned-adaptive-diversity.vercel.app')
    cfg.CDN_RECEIPT=receipt(cfg)
    validate(cfg)
    cfg.MEDIA_BASE='https://other.example.org/media'
    try:validate(cfg)
    except RuntimeError:pass
    else:raise ValueError("Wrong CDN accepted")
