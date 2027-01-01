"""Audit only the local media pack. No interaction or evaluation inputs."""
import hashlib,json,subprocess
from pathlib import Path
from collections import Counter
from concurrent.futures import ThreadPoolExecutor

def inspect(pair):
    base,row=pair
    path=base/(row["digest"]+".mp4")
    poster=path.with_suffix(".jpg")
    assert hashlib.sha256(path.read_bytes()).hexdigest()==row["digest"]
    assert hashlib.sha256(poster.read_bytes()).hexdigest()==row["poster_sha"]
    assert poster.read_bytes().startswith(b"\xff\xd8")
    assert row["duration_ms"]>=3800 and row["attribution"].strip()
    assert row["license_url"].startswith("https://creativecommons.org/")
    assert row["source"].startswith("https://commons.wikimedia.org/wiki/File:")
    subprocess.run(["ffmpeg","-v","error","-xerror","-threads","1","-i",path,
                    "-threads","1","-i",poster,"-map","0:v","-map","1:v","-f","null","-"],
                   check=True,timeout=45)
    return row["digest"]

def audit():
    base=Path(__file__).resolve().parents[1]/"starter"
    rows=json.loads((base/"index.json").read_text(encoding="utf-8"))
    assert len(rows)==len(list(base.glob("*.mp4")))==len(list(base.glob("*.jpg")))==1000
    assert sorted(Counter(m["category_name"] for m in rows).values())==[100]*10
    for key in ("source","page","digest","poster_sha","fingerprint"):
        assert len({m[key] for m in rows})==1000,key
    hashes=[int(m["fingerprint"],16) for m in rows]
    minimum=min((x^y).bit_count() for i,x in enumerate(hashes) for y in hashes[:i])
    assert minimum>=12
    with ThreadPoolExecutor(max_workers=4) as pool:
        verified=list(pool.map(inspect,[(base,m) for m in rows]))
    print(json.dumps(dict(verified=len(verified),minimum_hash_distance=minimum,
                      categories=Counter(m["category_name"] for m in rows),
                      licenses=Counter(m["license"] for m in rows),
                      total_ms=sum(m["duration_ms"] for m in rows)),indent=2))

if __name__=="__main__":
    audit()
