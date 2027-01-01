"""Operator-only ingestion. Inputs are local approved files, never client URLs."""
import argparse,hashlib,json,subprocess,tempfile
from pathlib import Path
from app.config import get_settings
from app.database import Base,SessionLocal,engine
from app.models import Video,Asset,Interaction,Revision,Provenance
from app.models.interaction import InteractionFeedback
from app.services.aggregates import rebuild,lock,label
from app.recommendation.user_signals import CONSUMPTION_EVENT_TYPES

def run(*args):
    return subprocess.check_output(args,timeout=120)

def probe(path):
    return float(run("ffprobe","-v","error","-show_entries","format=duration","-of","csv=p=0",path))

def import_clip(db,root,m):
    if m.get("approved") is not True or not all(str(m.get(k,"")).strip() for k in
        ("title","creator","source","rights","subcategory","category","file")):
        raise ValueError("Approved metadata and rights required")
    if not m["source"].startswith("https://") or type(m["tag"])!=int or m["tag"]<1:
        raise ValueError("Invalid source or primary tag")
    src=(root/m["file"]).resolve()
    if not src.is_relative_to(root) or src.suffix.lower()!=".mp4" or not src.is_file():
        raise ValueError("Local MP4 required")
    if db.query(Asset).filter_by(source=m["source"]).first():
        return "existing"
    if db.query(Video).filter(Video.category_id==m["tag"],Video.category_name!=m["category"]).first():
        raise ValueError("Inconsistent primary tag")
    with src.open("rb") as handle:
        original=hashlib.file_digest(handle,"sha256").hexdigest()
    if db.query(Asset).filter_by(digest=original).first():
        return "duplicate"
    settings=get_settings()
    dest=Path(settings.MEDIA_ROOT)
    dest.mkdir(exist_ok=True,parents=True)
    with tempfile.TemporaryDirectory(dir=dest.parent) as tmp:
        clip=Path(tmp)/"out.mp4"
        start=float(m.get("start",0))
        length=float(m.get("seconds",probe(src)))
        if start<0 or not 1<=length<=60:
            raise ValueError("Select a 1 to 60 second range")
        run("ffmpeg","-v","error","-xerror","-nostdin","-ss",str(start),"-i",src,
            "-map","0:v:0","-an","-map_metadata","-1","-t",str(length),"-vf",
            "scale=trunc(iw/2)*2:trunc(ih/2)*2","-c:v","libx264","-threads","2",
            "-pix_fmt","yuv420p","-movflags","+faststart",clip)
        seconds=probe(clip)
        if not 1<=seconds<=60.1:
            raise ValueError("Invalid encoded duration")
        digest=hashlib.sha256(clip.read_bytes()).hexdigest()
        # Match the starter catalog's 5 fps sampling and bit order.
        raw=run("ffmpeg","-v","error","-xerror","-threads","1","-i",clip,
                "-vf","fps=5,scale=9:8,format=gray","-threads","1","-f","rawvideo","-")
        if not raw or len(raw)%72:
            raise ValueError("Incomplete frame")
        bits=0
        for t in (.2,.5,.8):
            offset=int(t*(len(raw)//72))*72
            frame=raw[offset:offset+72]
            part=sum(int(frame[i]>frame[i-1])<<j for j,i in enumerate(i for i in range(72) if i%9))
            bits=(bits<<64)|part
        if any(a.digest==digest or (bits^int(a.fingerprint,16)).bit_count()<=9 for a in db.query(Asset)):
            return "duplicate"
        poster=Path(tmp)/"out.jpg"
        run("ffmpeg","-v","error","-ss",str(.5*seconds),"-i",clip,"-frames:v","1",poster)
        url=settings.MEDIA_BASE.rstrip("/")+"/"+digest
        v=Video(title=m["title"][:200],creator=m["creator"][:120],category_id=m["tag"],
                category_name=m["category"],video_url=url+".mp4",thumbnail_url=url+".jpg",
                duration_ms=round(seconds*1000),popularity_count=0,is_demo_asset=False)
        lock(db)
        db.add(v)
        db.flush()
        db.add(Asset(video_id=v.id,source=m["source"],rights=m["rights"],digest=digest,
                     fingerprint=f"{bits:048x}",subcategory=m["subcategory"]))
        db.flush()
        clip.replace(dest/(digest+".mp4"))
        poster.replace(dest/(digest+".jpg"))
        db.commit()
        return "imported"

def feedback(db,m):
    if m.get("origin")!="live" or not m.get("provider") or not m.get("receipt"):
        raise ValueError("Live provider and receipt required")
    if any(type(m.get(k))!=bool for k in ("effective","long")):
        raise ValueError("Two explicit Boolean flags required")
    lock(db)
    e=db.get(Interaction,m["interaction_id"])
    if not e or e.event_type not in CONSUMPTION_EVENT_TYPES or e.playing_time_ms<=0 or not db.get(Asset,e.video_id):
        raise ValueError("No eligible live event")
    f=InteractionFeedback(interaction_id=e.id,effective_view_flag=m["effective"],long_view_flag=m["long"])
    db.add(f)
    db.flush()
    db.add(Provenance(interaction_id=e.id,provider=m["provider"],receipt=m["receipt"]))
    label(db,e,f)
    db.commit()
    return "labelled"

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("command",choices=["import","feedback","rebuild","status"])
    parser.add_argument("manifest",type=Path,nargs="?")
    args=parser.parse_args()
    if get_settings().SEED_DEMO:
        raise ValueError("Use the dedicated live DB")
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        if db.query(Video).filter(Video.is_demo_asset.is_(True)).first():
            raise ValueError("Demo database refused")
        if not db.get(Revision,1) or args.command=="rebuild":
            rebuild(db)
        if args.command in ("import","feedback"):
            path=args.manifest.resolve()
            for i,m in enumerate(json.loads(path.read_text()),1):
                print(i,import_clip(db,path.parent,m) if args.command=="import" else feedback(db,m))
        print("Assets",db.query(Asset).count(),"Receipts",db.query(Provenance).count())
if __name__=="__main__":
    main()
