from fastapi import FastAPI
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from app.api.library import router,Base,get_db,get_current_user
from app.models.user import User
from app.models.video import Video
from app.models.interaction import Interaction

def check_private_library(tmp_path):
    eng=create_engine("sqlite:///"+str(tmp_path/"prefs.db"))
    Base.metadata.create_all(eng)
    sessions=sessionmaker(eng)
    with sessions() as s:
        s.add(Video(id=1,title="Fixture",creator="Studio",duration_ms=8000,
                    video_url="url",thumbnail_url="img",category_name="Nature",category_id=13))
        s.commit()
    def conn():
        with sessions() as s:
            yield s
    api=FastAPI()
    api.include_router(router)
    api.dependency_overrides[get_db]=conn
    api.dependency_overrides[get_current_user]=lambda: User(id=1)
    with TestClient(api) as c:
        path="/api/library"
        for key in ("save","follow","like","dislike"):
            for _ in range(2):
                res=c.post(path,json=dict(video_id=1,action=key))
                assert res.status_code==200
        assert res.json()==dict(like=[],dislike=[1],follow=["Studio"],save=[1],topics=[],ready=False)
        assert c.post(path,json=dict(action="topics",topics=["Bad"])).status_code==422
        assert c.post(path,json=dict(action="topics",topics=["Food"])).json()["ready"]
        assert c.post(path,json=dict(action="save",video_id=1,enabled=False)).json()["save"]==[]
        api.dependency_overrides[get_current_user]=lambda: User(id=2)
        assert c.get(path).json()["follow"]==[]
        with sessions() as s:
            assert s.query(Interaction).count()==0

if __name__=="__main__":
    from pathlib import Path
    import tempfile
    with tempfile.TemporaryDirectory() as tmp:
        check_private_library(Path(tmp))
