from fastapi import FastAPI
from pydantic import BaseModel
from pathlib import Path

app = FastAPI(title="saas-local_time")
ROOT = Path(__file__).resolve().parents[1]
SEARCH_FILES = [p for pat in ("README*", "CHANGELOG*", "docs/**/*.md", "*.md") for p in ROOT.glob(pat) if p.is_file()]

class Request(BaseModel):
    input: str
    options: dict = {}

@app.get("/")
def home():
    return {"name": "saas-local_time", "description": "Cache-friendly client-side local time rendering", "source": "https://github.com/basecamp/local_time"}

def _search(q: str, limit: int = 20):
    q = (q or "").strip().lower()
    if not q:
        return {"status": "error", "message": "missing q/input"}
    hits = []
    for path in SEARCH_FILES:
        try:
            lines = path.read_text(errors="ignore").splitlines()
        except Exception:
            continue
        for n, line in enumerate(lines, 1):
            if q in line.lower():
                hits.append({"file": str(path.relative_to(ROOT)), "line": n, "text": line.strip()[:300]})
                if len(hits) >= limit:
                    return {"status": "ok", "query": q, "matches": hits, "searched_files": len(SEARCH_FILES)}
    return {"status": "ok", "query": q, "matches": hits, "searched_files": len(SEARCH_FILES)}

@app.get("/run")
def run_get(q: str = "", limit: int = 20):
    return _search(q, limit)

@app.get("/find")
def find(q: str = "", limit: int = 20):
    return _search(q, limit)

@app.post("/run")
def run(req: Request):
    return _search(req.input, int(req.options.get("limit", 20)))
