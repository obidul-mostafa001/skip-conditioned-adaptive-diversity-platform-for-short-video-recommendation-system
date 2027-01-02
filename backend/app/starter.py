"""Install the supplied educational media pack, offline and idempotently."""
from pathlib import Path
from app.media_info import CATEGORIES
from collections import Counter
import hashlib,json,shutil
from app.catalog import Base,engine,SessionLocal,get_settings,Video,Asset,Revision,rebuild,lock

def install():
    config=get_settings()
    from app.release import validate
    validate(config)
    if config.SEED_DEMO:
        raise ValueError("Disable demo seeding")
    root=Path(__file__).resolve().parents[1]/"starter"
    out=Path(config.MEDIA_ROOT)
    out.mkdir(parents=True,exist_ok=True)
    manifest=json.loads((root/"index.json").read_text(encoding="utf-8"))
    if Counter(m["category_name"] for m in manifest) != Counter({c:100 for c in CATEGORIES}):
        raise ValueError("Expected exactly 100 clips per category")
    for name in ("digest","page","source","fingerprint","poster_sha"):
        if len({m[name] for m in manifest}) != 1000:
            raise ValueError(f"Duplicate {name}")
    for m in manifest:
        if (m["category_id"] != CATEGORIES.index(m["category_name"])+11 or
            not m["attribution"] or not m["license_url"].startswith("https://creativecommons.org/")):
            raise ValueError("Invalid category or credit")
    Base.metadata.create_all(engine)
    with SessionLocal() as db:
        if db.query(Video).filter_by(is_demo_asset=True).first():
            raise ValueError("Use a separate live DB")
        expected = {m["digest"] for m in manifest}
        if (db.query(Video).count()!=db.query(Asset).count() or
                any(a.digest not in expected for a in db.query(Asset))):
            raise ValueError("Use the separate Phase 18.1 database")
        if db.get(Revision,1) is None:
            rebuild(db)
        lock(db)
        by_source={a.source:a for a in db.query(Asset)}
        by_id={v.id:v for v in db.query(Video)}
        tags={(v.category_id,v.category_name) for v in by_id.values()}
        pending=[]
        for row in manifest:
            d=row["digest"]
            for ext,checksum in [(".mp4",d),(".jpg",row["poster_sha"])]:
                if len(d)!=64 or any(c not in "0123456789abcdef" for c in d):
                    raise ValueError("Invalid digest")
                if config.PRODUCTION:
                    continue
                file=root/(d+ext)
                if hashlib.sha256(file.read_bytes()).hexdigest()!=checksum:
                    raise ValueError(f"Checksum failure for {file.name}")
                if file.resolve()!=(out/file.name).resolve():
                    shutil.copyfile(file,out/file.name)
            url=config.MEDIA_BASE.rstrip("/")+"/"+d
            from app.media_info import portrait
            extra=portrait().get(d)
            if extra and not config.PRODUCTION:
                h=extra["hash"]
                src=root/"portrait"/(h+".mp4")
                if hashlib.sha256(src.read_bytes()).hexdigest()!=h:
                    raise ValueError("Portrait integrity failure")
                (out/"portrait").mkdir(exist_ok=True)
                if root.resolve()!=out.resolve():
                    shutil.copyfile(src,out/"portrait"/src.name)
            old=by_source.get(row["source"])
            if old:
                if old.digest!=d:
                    raise ValueError("Existing asset differs")
                v=by_id[old.video_id]
                v.video_url,v.thumbnail_url=url+".mp4",url+".jpg"
                continue
            if any(k==row["category_id"] and n!=row["category_name"] for k,n in tags):
                raise ValueError("Tag conflict")
            v=Video(**{k:row[k] for k in ("category_id","category_name","creator","duration_ms","title")},
                    popularity_count=0,is_demo_asset=False,video_url=url+".mp4",thumbnail_url=url+".jpg")
            db.add(v)
            pending.append((v,row))
        db.flush()
        for v,row in pending:
            db.add(Asset(video_id=v.id,**{k:row[k] for k in ("source","rights","digest","fingerprint","subcategory")}))
        db.commit()
        print("Installed catalog size",db.query(Asset).count())

if __name__=="__main__":
    install()
