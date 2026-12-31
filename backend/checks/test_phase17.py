"""Generated observations and a temporary database only."""
from math import log, sqrt
from types import SimpleNamespace
import pytest
from app.recommendation.recommendation_engine import ARMS, Observation, Snapshot, controller, normalize, rerank
from app.recommendation.user_signals import ConsumptionEvent, compute_user_signals


def obs(u,i,c=1,a=False,b=False):
    return Observation(u,i,c,24,100,1,a,b)


def test_retrieval():
    rows=[obs(1,0)]+[obs(2,i) for i in range(1,502)]+[obs(3,999,2,True,True)]
    s=Snapshot(rows,1,{e.item:e.tag for e in rows})
    assert len(s.scores)==500 and 999 in s.scores and 0 not in s.scores
    assert list(s.scores)==sorted(list(range(1,502)),key=str)[:499]+[999]
    assert s.raw_hybrid[999]==pytest.approx(log(1+(2+5*2/503)/6)+.5*log(5/6))


def test_cosine_affinity():
    rows=[obs(1,1),obs(1,1),obs(2,1),obs(2,2),obs(3,2),obs(4,3,2)]
    s=Snapshot(rows,1,{1:1,2:1,3:2},preview=True)
    assert s.raw_cf=={2:.5,3:0}
    assert s.raw_hybrid[2]==pytest.approx(log(2)+.5*log((2+5*5/6)/(7*5/6)))
    assert s.scores[2]["relevance_score"]==1
    assert normalize({1:3,2:3})=={1:0,2:0}


def test_preview():
    rows=[Observation(1,1,1,1,10,1)]
    with pytest.raises(ValueError,match="flags"):
        Snapshot(rows,1,{1:1})
    assert Snapshot(rows,1,{1:1},preview=True).rank()[1]==[]
    with pytest.raises(ValueError,match="500"):
        Snapshot([obs(1,1)],1,{1:1})


def test_window():
    history=[ConsumptionEvent(i,i%2,24,100,timestamp=t) for i,t in enumerate([0,1,1,2,3,4,5])]
    s=compute_user_signals(history[::-1]+[ConsumptionEvent(10,1,0,100,timestamp=6)])
    assert s.effective_history_count==6 and s.h_value==.4 and s.q_value==pytest.approx(.76)
    one=compute_user_signals([ConsumptionEvent(1,1,101,100)])
    assert one.q_value==0 and one.h_value==1


def test_coefficients():
    sig=SimpleNamespace(q_value=.76,h_value=.6)
    assert [controller(m,sig)["gamma"] for m in ARMS]==pytest.approx(
        [.49704,0,.1,.378,.05854667723,.61884266138*.6,1.09*.59756992*.6])
    for q,h,g in [(1,1,.999),(0,1,0),(1,0,0)]:
        assert controller("qh",SimpleNamespace(q_value=q,h_value=h))["gamma"]==g


def test_binary():
    items=rerank({i:{"relevance_score":1} for i in range(4)},{0:1,1:1,2:2,3:1},.2,5)
    assert [r["video_id"] for r in items]==[0,2,1,3]
    assert [r["final_score"] for r in items]==[1,1,.75,.75]


@pytest.mark.parametrize("arm",ARMS)
def test_prefixes(arm):
    rows=[obs(1,0)]+[obs(2,i,i%8) for i in range(1,501)]
    s=Snapshot(rows,1,{r.item:r.tag for r in rows})
    full=s.rank(arm,20)[1]
    assert len(full)==20
    for k in [5,10]:
        assert full[:k]==s.rank(arm,k)[1]
    for r in full:
        assert r["relevance_score"]==.75*r["cf_score"]+.25*r["hybrid_score"]


def test_api(tmp_path,monkeypatch):
    monkeypatch.setenv("DATABASE_URL","sqlite:///"+str(tmp_path/"scratch.db"))
    monkeypatch.setenv("SEED_DEMO", "true")
    from fastapi.testclient import TestClient
    from app.main import app,engine
    from app.core.security import get_current_user
    assert engine.url.database==str(tmp_path/"scratch.db")
    app.dependency_overrides[get_current_user]=lambda:SimpleNamespace(id=1)
    try:
        with TestClient(app) as c:
            assert c.get("/health").json()["default_controller"]=="qh"
            path="/api/recommendations"
            first=c.get(path).json()
            assert "preview" in first["data_source_label"] and len(first["items"])==10
            assert c.get(path+"?fixed_gamma=0.4").status_code==422
            assert c.get(path+"?controller_type=additive").status_code==422
            i=first["items"][0]["video"]["id"]
            payload=dict(video_id=i,event_type="next",playing_time_ms=100,playback_started=False)
            assert c.post("/api/interactions",json=payload).json()["playing_time_ms"]==0
            assert c.get(path).json()["signals"]["is_cold_start"]
            payload.update(playback_started=True,client_event_id="demo")
            for replay in [False,True]:
                assert c.post("/api/interactions",json=payload).json()["deduplicated"]==replay
            nxt=c.post(path+"/next",json={}).json()
            assert i not in [r["video"]["id"] for r in nxt["items"]]
            root="/api/researcher/"
            assert c.get(root+"controller").json()==nxt["controller"]
            assert c.get(root+"user-signals").json()["signals"]==nxt["signals"]
            comp=c.get(root+"comparison").json()
            assert comp["snapshot_id"] and len(comp["methods"])==7
            assert comp["methods"][0]["items"][:10]==nxt["items"]
            report=c.get(root+"validation-summary").json()
            assert report["split"]=="development_validation" and len(report["rows"])==7
            assert set(report)==set("split k users reached targets retrieved rows".split())
    finally:
        app.dependency_overrides.clear()
