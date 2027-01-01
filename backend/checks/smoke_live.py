"""Run as python -m checks.smoke_live in a new process. Only an isolated temporary DB."""
import os,tempfile,logging
from pathlib import Path
from urllib.parse import urlparse
from fastapi.testclient import TestClient
logging.getLogger("httpx").setLevel(logging.WARNING)
with tempfile.TemporaryDirectory() as tmp:
    os.environ.update(SEED_DEMO="false",DATABASE_URL="sqlite:///"+tmp+"/check.db",MEDIA_ROOT=tmp+"/media",MEDIA_BASE="http://testserver/media")
    from app.starter import install
    from app.main import app
    from app.catalog import SessionLocal,import_clip,probe,Asset
    install()
    install()
    with TestClient(app) as c:
        stats=c.get("/api/videos/catalog/status").json()
        print(stats)
        assert stats["assets"]==1000 and stats["observed_items"]==0
        assert len(stats["categories"])==10 and set(stats["categories"].values())=={100}
        videos=[v for offset in (0,500) for v in c.get(f"/api/videos?limit=500&offset={offset}").json()]
        assert len(c.get("/api/videos?category_id=11&limit=200").json())==100
        assert c.get("/api/videos?search=xyzxyzxyz").json()==[]
        assert len(videos)==1000
        for v in videos:
            assert c.get(v["video_url"],headers={"Range":"bytes=0-99"}).status_code==206
            assert c.get(v["thumbnail_url"]).content[:2]==b"\xff\xd8"
            assert v["media_credit"]["license_url"].startswith("https://creativecommons.org/")
        token=c.post("/api/auth/register",json={"username":"fixture","email":"fixture@example.com","password":"Temp-Only-1824"}).json()["access_token"]
        c.headers["Authorization"]="Bearer "+token
        batch=c.get("/api/recommendations").json()
        video=batch["items"][0]["video"]
        payload=dict(video_id=video["id"],playing_time_ms=1100,event_type="next",client_event_id="stable")
        for retry in [False,True]:
            assert c.post("/api/interactions",json=payload).json()["deduplicated"]==retry
        new=c.get("/api/recommendations").json()
        assert video["id"] not in [r["video"]["id"] for r in new["items"]]
        assert new["candidate_pool_size"]==500 and "preview" in new["data_source_label"]
        assert c.get("/api/videos/catalog/status").json()["missing_flags"]==1
        assert len(c.get("/api/researcher/comparison").json()["methods"])==7
        with SessionLocal() as db:
            item=db.query(Asset).first()
            assert import_clip(db,Path(tmp)/"media",dict(file=item.digest+".mp4",creator="fixture",title="copy",
                source="https://example.org/copy",rights="fixture",approved=True,category=video["category_name"],
                subcategory="copy",tag=video["category_id"]))=="duplicate"
    print("Live smoke passed")
