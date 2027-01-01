"""Prepare a batch of local MP4s for manual review. No automatic approval."""
import argparse,json
from pathlib import Path
from urllib.parse import quote
p=argparse.ArgumentParser()
p.add_argument("directory",type=Path)
args=p.parse_args()
pending=Path(__file__).with_name("pending.json")
queue=json.loads(pending.read_text()) if pending.exists() else []
by_id={r["nasa_id"]:r for r in queue}
rows=[]
for f in sorted(args.directory.glob("*.mp4")):
    r=by_id.get(f.stem)
    rows.append(dict(file=f.name,title=r["title"] if r else f.stem,
        creator="",source="https://images.nasa.gov/details/"+quote(f.stem,safe="") if r else "",
        category="",subcategory="",tag=None,rights="",start=0,seconds=20,approved=False))
with (args.directory/"review.json").open("x") as out:
    json.dump(rows,out,indent=2)
print(len(rows),"pending. Verify credits, title, rights, excerpt, tags and approval for each record.")
