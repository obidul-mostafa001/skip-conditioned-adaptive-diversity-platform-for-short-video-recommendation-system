from collections import Counter, defaultdict
from app.models.catalog import Totals, Pair, Revision, Seen
from sqlalchemy import select
from datetime import datetime, timezone
from uuid import uuid4
from fastapi import HTTPException
from app.config import get_settings
from app.models.interaction import Interaction, InteractionFeedback, RecommendationLog
from app.models.video import Video
from app.recommendation.recommendation_engine import ARMS, Observation, Snapshot
from app.recommendation.user_signals import CONSUMPTION_EVENT_TYPES
from app.schemas.video import VideoResponse


def live(db, user_id, override):
    if override is not None:
        raise HTTPException(422, "Controller coefficients are frozen")
    version = db.scalar(select(Revision.value))
    videos = {v.id:v for v in db.query(Video).all()}
    totals = db.query(Totals).all()
    counts = Counter({t.item:t.plays for t in totals})
    complete = bool(totals) and all(t.plays==t.labelled for t in totals)
    engagement = Counter({t.item:t.engagement for t in totals}) if complete else Counter()
    audience = {t.item:t.viewers for t in totals}
    pairs = defaultdict(dict)
    for p in db.query(Pair).join(Seen,Seen.item==Pair.right_id).filter(Seen.viewer==user_id):
        pairs[p.left_id][p.right_id] = p.common
    rows = db.query(Interaction).filter(Interaction.user_id==user_id,
        Interaction.event_type.in_(CONSUMPTION_EVENT_TYPES),Interaction.playing_time_ms>0,
        Interaction.duration_ms>0).order_by(Interaction.id)
    events = [Observation(i.user_id,i.video_id,i.category_id,i.playing_time_ms,i.duration_ms,i.timestamp)
              for i in rows]
    if db.scalar(select(Revision.value)) != version:
        raise HTTPException(409,"Catalog changed. Refresh the ranking.")
    snap = Snapshot(events,user_id,{i:v.category_id for i,v in videos.items()},preview=True,
                    stats=(counts,engagement,audience,pairs,complete))
    issues = list(snap.issues)
    if any(v.is_demo_asset for v in videos.values()):
        issues.append("Demo assets")
    label = "Live preview · " + " · ".join(issues) if issues else "Live ranking · frozen rules"
    return videos, snap, dict(data_source_label=label, signals=vars(snap.signals),
                              candidate_pool_size=len(snap.scores))


def slate(videos, snap, mode, depth):
    ctrl, items = snap.rank(mode, depth)
    counts = Counter(snap.tags[r["video_id"]] for r in items)
    n = len(items)
    ild = 1-sum(x*(x-1) for x in counts.values())/(n*(n-1)) if n > 1 else 0.
    for row in items:
        row["video"] = VideoResponse.model_validate(videos[row["video_id"]])
    return dict(controller=ctrl, items=items, unique_categories=len(counts), intra_list_diversity=ild)


def generate_and_log_recommendations(db, user_id, controller_type=None, fixed_gamma_val=None, persist_logs=True):
    videos, snap, meta = live(db,user_id,fixed_gamma_val)
    mode = controller_type or "qh"
    result = slate(videos,snap,mode,10)
    batch = str(uuid4())
    now = datetime.now(timezone.utc)
    version = get_settings().ALGORITHM_VERSION + ("-preview" if "preview" in meta["data_source_label"] else "")
    if persist_logs:
        for r in result["items"]:
            db.add(RecommendationLog(batch_id=batch,user_id=user_id,category_id=snap.tags[r["video_id"]],
                   q_value=snap.signals.q_value,h_value=snap.signals.h_value,controller_type=mode,
                   algorithm_version=version,timestamp=now,
                   **{k:r[k] for k in ("video_id","cf_score","popularity_score","relevance_score",
                                        "category_penalty","gamma","final_score","rank")}))
        db.commit()
    return dict(**meta, **result, batch_id=batch, algorithm_version=version, generated_at=now)


def generate_controlled_comparison(db,user_id,fixed_gamma_val=None):
    videos, snap, meta = live(db,user_id,fixed_gamma_val)
    return dict(**meta, snapshot_id=str(uuid4()), default_controller="qh",
                methods=[dict(method_key=m,label=label,**slate(videos,snap,m,20))
                         for m,(label,_) in ARMS.items()])


def load_validation_summary():
    """Static transcription of DSAT main table. No runtime dataset or file access."""
    table = {"none": (.002886,25,6.131), "fixed": (.002878,25,8.226),
             "h": (.002832,25,7.459), "qh": (.002856,25,7.402),
             "fixed_ref": (.002834,24,7.418), "h_ref": (.002898,26,7.441),
             "mean_q": (.002842,25,7.494)}
    return dict(split="development_validation", k=10, users=3106, reached=210,
                targets=4830, retrieved=224,
                rows=[dict(label=ARMS[m][0],ndcg=n,hits=h,tags=t) for m,(n,h,t) in table.items()])
