"""Incremental sufficient statistics, committed atomically with the live event."""
from sqlalchemy import update, select
from app.models.catalog import Totals, Seen, Pair, Revision, Provenance
from app.models.interaction import Interaction, InteractionFeedback
from app.recommendation.user_signals import CONSUMPTION_EVENT_TYPES

def lock(db):
    if db.execute(update(Revision).where(Revision.id==1).values(value=Revision.value+1)).rowcount != 1:
        raise RuntimeError("Initialize live statistics before serving")

def add(db,event):
    item,u=event.video_id,event.user_id
    total=db.get(Totals,item)
    if total is None:
        total=Totals(item=item,plays=0,viewers=0)
        db.add(total)
    total.plays+=1
    if db.get(Seen,(u,item)) is not None:
        return
    total.viewers+=1
    prior=list(db.scalars(select(Seen.item).where(Seen.viewer==u)))
    db.add(Seen(viewer=u,item=item))
    if not prior:
        return
    known={p.right_id:p for p in db.query(Pair).filter(Pair.left_id==item,Pair.right_id.in_(prior))}
    for j in prior:
        if j in known:
            known[j].common+=1
        else:
            db.add(Pair(left_id=item,right_id=j,common=1))
    db.query(Pair).filter(Pair.left_id.in_(known.keys()),Pair.right_id==item).update(
        {Pair.common:Pair.common+1},synchronize_session=False)
    for j in set(prior)-known.keys():
        db.add(Pair(left_id=j,right_id=item,common=1))

def label(db,event,f):
    t=db.get(Totals,event.video_id)
    t.labelled+=1
    t.engagement+=int(f.effective_view_flag)+int(f.long_view_flag)

def rebuild(db):
    if db.get(Revision,1) is None:
        db.add(Revision(id=1,value=0))
        db.flush()
    lock(db)
    for cls in (Pair,Seen,Totals):
        db.query(cls).delete()
    events=db.query(Interaction).filter(Interaction.event_type.in_(CONSUMPTION_EVENT_TYPES),
        Interaction.playing_time_ms>0,Interaction.duration_ms>0).order_by(Interaction.id)
    for event in events.yield_per(500):
        add(db,event)
        db.flush()
        f=db.get(InteractionFeedback,event.id)
        if f and db.get(Provenance,event.id):
            label(db,event,f)
    db.commit()
