import json
"""Exercise the storage contract with a fake bucket. No network or credentials."""
from types import SimpleNamespace
from pathlib import Path
import sys, io
from app import cloud
import pytest
pytestmark=pytest.mark.skipif(not list(Path("starter").glob("*.mp4")),reason="Media pack required")

def test_upload_contract(monkeypatch):
    uploads={}
    def upload(path,bucket,key,ExtraArgs):
        assert bucket=="fixtures"
        assert ExtraArgs["ContentType"] in {"video/mp4","image/jpeg"}
        uploads["https://cdn.example.org/"+key]=Path(path)
    def fetch(req,timeout):
        assert req.get_header("Range")=="bytes=0-99"
        data=io.BytesIO(uploads[req.full_url].read_bytes()[:100])
        data.status=206
        return data
    monkeypatch.setattr(cloud,"get_settings",lambda: SimpleNamespace(MEDIA_BASE="https://cdn.example.org/media"))
    monkeypatch.setattr(cloud,"urlopen",fetch)
    monkeypatch.setitem(sys.modules,"boto3",SimpleNamespace(client=lambda *a,**kw:SimpleNamespace(upload_file=upload)))
    cloud.publish("fixtures",True)
    assert len(uploads)==2000+len(json.loads(Path("starter/portrait.json").read_text()))
