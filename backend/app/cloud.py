"""Publish only the checksum-verified starter assets to operator-owned S3."""
import argparse,hashlib,json,os
from pathlib import Path
from urllib.request import Request,urlopen
from app.config import get_settings

def publish(bucket,apply):
    root=Path(__file__).resolve().parents[1]/"starter"
    rows=json.loads((root/"index.json").read_text(encoding="utf8"))
    files={}
    for m in rows:
        for ext,mime,key in [(".mp4","video/mp4","digest"),(".jpg","image/jpeg","poster_sha")]:
            name=m["digest"]+ext
            if Path(name).name!=name or hashlib.sha256((root/name).read_bytes()).hexdigest()!=m[key]:
                raise ValueError(name)
            files[name]=(mime,m[key])
    if len(files)!=2000:
        raise ValueError("Incomplete pack")
    for item in json.loads((root/"portrait.json").read_text()).values():
        digest=item["hash"]
        name="portrait/"+digest+".mp4"
        if hashlib.sha256((root/name).read_bytes()).hexdigest()!=digest:
            raise ValueError("Invalid portrait")
        files[name]=("video/mp4",digest)
    print(len(files),"assets verified")
    if not apply:
        return
    import boto3
    base=get_settings().MEDIA_BASE.rstrip("/")
    if not bucket or not base.startswith("https://"):
        raise ValueError("Set bucket and HTTPS MEDIA_BASE")
    client=boto3.client("s3",endpoint_url=os.getenv("S3_ENDPOINT"))
    for name,(mime,digest) in files.items():
        client.upload_file(str(root/name),bucket,"media/"+name,ExtraArgs={
            "ContentType":mime,"CacheControl":"public,max-age=31536000,immutable",
            "Metadata":{"sha256":digest}})
        with urlopen(Request(base+"/"+name,headers={"Range":"bytes=0-99"}),timeout=30) as r:
            if r.status!=206 or r.read(100)!=(root/name).read_bytes()[:100]:
                raise ValueError("Check CDN ranges for "+name)
    print("Uploads and delivery checks complete")
    from app.release import receipt
    print("CDN_RECEIPT="+receipt(get_settings()))

if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("--apply",action="store_true")
    opts=parser.parse_args()
    publish(os.getenv("S3_BUCKET"),opts.apply)
