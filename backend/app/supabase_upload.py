"""Local-only uploader. Default action verifies the original ZIP, no network."""
import argparse, getpass, hashlib, json, time
from pathlib import Path
from types import SimpleNamespace
from zipfile import ZipFile
from urllib.request import Request,urlopen
from app.supa import project,public,BUCKET
from app.release import receipt

ROOT=Path(__file__).resolve().parents[1]/"starter"
PREFIX="Phase18.3/backend/starter/"

def entries():
    for row in json.loads((ROOT/"index.json").read_text(encoding="utf8")):
        yield row["digest"]+".mp4","video/mp4",row["digest"]
        yield row["digest"]+".jpg","image/jpeg",row["poster_sha"]
    for alt in json.loads((ROOT/"portrait.json").read_text()).values():
        yield "portrait/"+alt["hash"]+".mp4","video/mp4",alt["hash"]

def check(archive):
    files=list(entries())
    if len(set(n for n,_,_ in files))!=2081:
        raise ValueError("Unexpected inventory")
    total=0
    for name,_,digest in files:
        data=archive.read(PREFIX+name)
        if hashlib.sha256(data).hexdigest()!=digest:
            raise ValueError("Invalid asset "+name)
        total+=len(data)
    print(f"Verified {len(files)} media files, {total/1e6:.2f} MB")
    return files

def connect(ref,region):
    import boto3
    from botocore.config import Config
    return boto3.client("s3",region_name=region,
        endpoint_url=f"https://{ref}.storage.supabase.co/storage/v1/s3",
        aws_access_key_id=getpass.getpass("Storage S3 access key ID (hidden): ").strip(),
        aws_secret_access_key=getpass.getpass("Storage S3 secret (hidden): ").strip(),
        config=Config(signature_version="s3v4",s3={"addressing_style":"path"},
            request_checksum_calculation="when_required",response_checksum_validation="when_required",
            retries={"max_attempts":5,"mode":"standard"}))

def confirm(url,data):
    for attempt in range(4):
        try:
            with urlopen(Request(url,headers={"Range":"bytes=0-99","Accept-Encoding":"identity"}),timeout=25) as r:
                if r.status==206 and r.read(100)==data[:100] and r.headers.get("Content-Range")==f"bytes 0-99/{len(data)}":
                    return
        except OSError:
            pass
        if attempt<3:time.sleep(2**attempt)
    raise RuntimeError("Public range check failed. Inspect bucket access, file size and HTTP 206: "+url)

def sync(client,archive,files,base,sample=False):
    pages=client.get_paginator("list_objects_v2").paginate(Bucket=BUCKET,Prefix="media/")
    existing={o["Key"]:o["Size"] for page in pages for o in page.get("Contents",[])}
    sent=0
    for i,(name,mime,digest) in enumerate(files[:2] if sample else files,1):
        data=archive.read(PREFIX+name)
        key="media/"+name
        if key in existing:
            if existing[key]!=len(data):
                raise ValueError("Existing file size differs, refusing overwrite: "+key)
        else:
            client.put_object(Bucket=BUCKET,Key=key,Body=data,ContentType=mime,
                              CacheControl="public, max-age=31536000")
            sent+=1
        confirm(base+"/"+name,data)
        if i%25==0:print("Checked",i,"new uploads",sent,flush=True)
    if sample:
        print("Sample passed. Run with --apply for the complete inventory.")
    else:
        print("New uploads",sent,"verified",len(files))
        print("CDN_RECEIPT="+receipt(SimpleNamespace(MEDIA_BASE=base)))

def main():
    parser=argparse.ArgumentParser()
    parser.add_argument("archive",type=Path)
    mode=parser.add_mutually_exclusive_group()
    mode.add_argument("--sample",action="store_true")
    mode.add_argument("--apply",action="store_true")
    parser.add_argument("--region",default="ap-south-1")
    args=parser.parse_args()
    with ZipFile(args.archive) as archive:
        files=check(archive)
        if args.sample or args.apply:
            ref=project(input("Project URL: "))
            base=public(ref)
            print("Delivery URL",base)
            sync(connect(ref,args.region),archive,files,base,args.sample)

if __name__=="__main__":main()
