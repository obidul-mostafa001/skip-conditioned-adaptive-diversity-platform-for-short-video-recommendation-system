import json
from functools import lru_cache
from pathlib import Path
CATEGORIES = ["Technology", "Sports", "Nature", "Travel", "Food", "Animals",
              "Education", "Entertainment", "Science", "Lifestyle"]

@lru_cache(maxsize=1)
def credits():
    path=Path(__file__).resolve().parents[1]/"starter"/"index.json"
    if not path.exists():
        return {}
    return {m["digest"]:{k:m[k] for k in ("license", "license_url", "attribution",
            "start_seconds", "source_title", "credit")} for m in json.loads(path.read_text(encoding="utf-8"))}

@lru_cache(maxsize=1)
def portrait():
    p=Path(__file__).resolve().parents[1]/"starter"/"portrait.json"
    return json.loads(p.read_text()) if p.exists() else {}
