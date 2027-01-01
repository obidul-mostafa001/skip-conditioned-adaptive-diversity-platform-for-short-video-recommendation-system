import pytest

@pytest.fixture
def session():
    from sqlalchemy import create_engine
    from sqlalchemy.orm import Session
    from app.catalog import rebuild,Base
    engine=create_engine("sqlite://")
    Base.metadata.create_all(engine)
    with Session(engine) as db:
        rebuild(db)
        yield db

def test_cache_matches_direct(session):
    from app.catalog import Video,Asset,feedback,rebuild,Interaction
    from app.services.event_service import record_interaction
    from app.schemas.interaction import InteractionCreateRequest
    from app.services.recommendation_service import live
    from app.recommendation.recommendation_engine import Observation,Snapshot,ARMS
    db=session
    tags={i:i%7 for i in range(1,509)}
    for i,t in tags.items():
        db.add(Video(id=i,title=str(i),creator="fixture",category_id=t,category_name=str(t),
            video_url=str(i),thumbnail_url=str(i),duration_ms=100,is_demo_asset=False))
        db.add(Asset(video_id=i,source=str(i),digest=str(i),rights="fixture",fingerprint=str(i),subcategory="fixture"))
    db.commit()
    rows=[]
    for n,(u,i) in enumerate([(1,1),(1,2),(1,1),(2,1),(2,3),(3,3),(3,1),(3,2),(3,4)]):
        e,_=record_interaction(db,u,InteractionCreateRequest(video_id=i,event_type="next",
            playing_time_ms=50,client_event_id=str(n)))
        m=dict(interaction_id=e.id,origin="live",provider="fixture",receipt=str(n),effective=True,long=bool(n%2))
        feedback(db,m)
        rows.append(Observation(u,i,tags[i],50,100,e.timestamp,True,bool(n%2)))
    for i in range(5,509):
        db.add(Interaction(user_id=i,video_id=i,category_id=tags[i],event_type="next",
                           playing_time_ms=50,duration_ms=100))
    db.commit()
    rebuild(db)
    for e in db.query(Interaction).filter(Interaction.video_id>=5).all():
        feedback(db,dict(interaction_id=e.id,origin="live",provider="fixture",
                         receipt="p"+str(e.id),effective=False,long=False))
        rows.append(Observation(e.user_id,e.video_id,e.category_id,50,100,e.timestamp,False,False))
    direct=Snapshot(rows,1,tags)
    for attempt in range(2):
        cached=live(db,1,None)[1]
        assert not cached.issues
        assert cached.scores==direct.scores
        for arm in ARMS:
            for k in [5,10,20]:
                assert cached.rank(arm,k)==direct.rank(arm,k)
        rebuild(db)

def test_refuse_untrusted(session):
    from app.catalog import feedback,import_clip
    with pytest.raises(ValueError):
        feedback(session,dict(origin="browser"))
    with pytest.raises(ValueError):
        import_clip(session,None,dict(approved=False))
