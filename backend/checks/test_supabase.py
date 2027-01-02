from types import SimpleNamespace
from sqlalchemy.engine import make_url
import pytest
from app import supa, supabase_upload as up

def test_config():
    ref="x"*20
    s=SimpleNamespace(SUPABASE_PROJECT_URL=f"https://{ref}.supabase.co/",SUPABASE_POOLER_HOST="aws-1-ap-south-1.pooler.supabase.com",SUPABASE_DB_PASSWORD="A:/%?@# +")
    supa.configure(s)
    u=make_url(s.DATABASE_URL)
    assert u.password==s.SUPABASE_DB_PASSWORD and u.port==5432 and u.username=="postgres."+ref
    assert s.PRIVATE_SCHEMA and u.query["sslmode"]=="require"
    assert s.MEDIA_BASE==f"https://{ref}.supabase.co/storage/v1/object/public/drift-media/media"
    with pytest.raises(ValueError):supa.project("https://host.invalid")

def test_resume(monkeypatch):
    seen=[]
    class Client:
        def get_paginator(self,op):return self
        def paginate(self,**kw):return [{"Contents":[{"Key":"media/a","Size":3}]}]
        def put_object(self,**kw):seen.append(kw["Key"])
    z=SimpleNamespace(read=lambda n:b"abc")
    verified=[]
    monkeypatch.setattr(up,"confirm",lambda u,b:verified.append(u))
    up.sync(Client(),z,[("a","video/mp4",""),("b","image/jpeg","")],"https://fixture",True)
    assert len(verified)==2 and seen==["media/b"]

def test_no_overwrite():
    class C:
        def get_paginator(self,op):return self
        def paginate(self,**kw):return [{"Contents":[{"Key":"media/a","Size":2}]}]
    with pytest.raises(ValueError):
        up.sync(C(),SimpleNamespace(read=lambda n:b"abc"),[("a","video/mp4","")],"",True)
