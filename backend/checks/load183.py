"""Only run on an isolated loopback PostgreSQL fixture."""
import os, time, statistics, json, uuid, logging
from concurrent.futures import ThreadPoolExecutor
from fastapi.testclient import TestClient
from app.main import app,settings
from app.database import SessionLocal,engine
from app.models.user import User
if engine.url.host!='127.0.0.1' or os.getenv("DISPOSABLE_DB")!="yes" or settings.PRODUCTION:
    raise SystemExit("Use an isolated loopback fixture database")
with SessionLocal() as db:
    if db.query(User).count():raise SystemExit("Requires empty viewer tables")
settings.REQUIRE_CONSENT=True
logging.disable(logging.INFO)
with TestClient(app) as client:
    def register(i):
        r=client.post("/api/auth/register",json=dict(username=f"viewer{i}",email=f"viewer{i}@example.org",password=uuid.uuid4().hex))
        assert r.status_code==201,r.text
        return {"Authorization":"Bearer "+r.json()["access_token"]}
    identities=[register(i) for i in range(8)]
    settings.ADMIN_USER_ID=client.get('/api/auth/me',headers=identities[0]).json()['id']
    assert client.get('/api/ops').status_code==401
    assert client.get('/api/ops',headers=identities[1]).status_code==403
    assert client.get('/ready').status_code==200
    assert client.post('/api/interactions',headers=identities[1],json={'video_id':1,'event_type':'next'}).status_code==403
    def worker(h):
        def post(path,payload):
            r=client.post('/api/'+path,headers=h,json=payload)
            assert r.is_success,r.text
            return r.json()
        post('library',dict(action='consent',enabled=True))
        samples=[]
        seen=set()
        for j in range(4):
            t=time.perf_counter()
            b=post('recommendations/next',dict(controller_type='qh'))
            mid=time.perf_counter()
            v=b['items'][0]['video']
            assert v['id'] not in seen and b['candidate_pool_size']==500
            if not j:assert b['signals']['effective_history_count']==0 and 'preview' in b['data_source_label']
            seen.add(v['id'])
            event=dict(event_type='next',video_id=v['id'],playing_time_ms=400,client_event_id=uuid.uuid4().hex)
            assert post('interactions',event)['event_type']=='skipped'
            samples.append((mid-t,time.perf_counter()-mid))
            assert post('interactions',event)['deduplicated']
        post('library',dict(action='consent',enabled=False))
        assert client.post('/api/interactions',headers=h,json=event).status_code==403
        return samples
    with ThreadPoolExecutor(8) as p:
        results=sum(p.map(worker,identities),[])
    ops=client.get('/api/ops',headers=identities[0]).json()
    assert ops['events']=={'skipped':32},ops
    report={'workers':8,'cycles':len(results),'scope':'FastAPI TestClient + PostgreSQL, no network or CDN','ops':ops}
    for label,x in zip(['recommendations','write'],zip(*results)):
        report[label]={'median_ms':round(statistics.median(x)*1000,1),'p95_ms':round(sorted(x)[30]*1000,1)}
    print(json.dumps(report))
