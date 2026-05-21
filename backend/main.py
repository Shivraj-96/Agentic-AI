from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
import csv, io, json, asyncio
from rag_engine import rag_engine

# ── App ───────────────────────────────────────────────────────────────────────
app = FastAPI(title="Agentic Data Analyst API", version="2.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ── Startup: initialize RAG engine ───────────────────────────────────────────
@app.on_event("startup")
async def startup():
    print("[Server] Starting RAG engine initialization...")
    loop = asyncio.get_event_loop()
    await loop.run_in_executor(None, rag_engine.initialize)
    print("[Server] Ready!")

# ── Models ────────────────────────────────────────────────────────────────────
class ChatRequest(BaseModel):
    message: str

class ModelRequest(BaseModel):
    model: str

# ── Helpers ───────────────────────────────────────────────────────────────────
def parse_csv_text(text: str):
    reader = csv.DictReader(io.StringIO(text))
    rows = list(reader)
    headers = reader.fieldnames or []
    return headers, rows

def compute_stats(headers, rows):
    stats = {}
    for col in headers:
        vals = []
        for row in rows:
            try:
                v = float(str(row.get(col, "")).replace(",", ""))
                vals.append(v)
            except:
                pass
        if vals:
            stats[col] = {
                "min":   round(min(vals), 2),
                "max":   round(max(vals), 2),
                "mean":  round(sum(vals) / len(vals), 2),
                "count": len(vals),
                "sum":   round(sum(vals), 2),
            }
    return stats

def csv_sample(rows, n=40):
    sample_rows = rows[:n]
    if not sample_rows:
        return ""
    keys = list(sample_rows[0].keys())
    lines = [",".join(keys)]
    for r in sample_rows:
        lines.append(",".join(str(r.get(k, "")) for k in keys))
    return "\n".join(lines)

# ── Routes ────────────────────────────────────────────────────────────────────

@app.get("/health")
def health():
    return {
        "status": "ok",
        "rag_ready": rag_engine.initialized,
        "model": rag_engine.model,
    }

@app.post("/model")
def set_model(req: ModelRequest):
    rag_engine.model = req.model
    rag_engine.initialized = False
    import threading
    threading.Thread(target=rag_engine.initialize, daemon=True).start()
    return {"status": "reinitializing", "model": req.model}

@app.post("/upload")
async def upload_csv(file: UploadFile = File(...)):
    if not file.filename.endswith(".csv"):
        raise HTTPException(400, "Only CSV files are supported")

    content = await file.read()
    text = content.decode("utf-8", errors="ignore")
    headers, rows = parse_csv_text(text)

    if not rows:
        raise HTTPException(400, "CSV file is empty or invalid")

    stats   = compute_stats(headers, rows)
    sample  = csv_sample(rows, 40)

    # Store full data for chart rendering
    app.state.csv_rows    = rows
    app.state.csv_headers = headers
    app.state.csv_stats   = stats

    return {
        "filename": file.filename,
        "rows":     len(rows),
        "headers":  headers,
        "stats":    stats,
        "sample":   sample,
    }

@app.post("/analyze")
async def analyze():
    if not hasattr(app.state, "csv_rows"):
        raise HTTPException(400, "No CSV uploaded yet")

    if not rag_engine.initialized:
        raise HTTPException(503, "RAG engine still initializing, please wait")

    rows    = app.state.csv_rows
    headers = app.state.csv_headers
    stats   = app.state.csv_stats
    sample  = csv_sample(rows, 40)

    loop   = asyncio.get_event_loop()
    result = await loop.run_in_executor(
        None,
        lambda: rag_engine.analyze_csv(
            csv_summary=f"{len(rows)} rows, {len(headers)} columns",
            headers=headers,
            stats=stats,
            sample=sample,
        )
    )

    # Attach actual row data for chart rendering
    result["rows"]    = rows[:60]
    result["headers"] = headers
    result["stats"]   = stats

    return result

@app.post("/chat")
async def chat(req: ChatRequest):
    if not rag_engine.initialized:
        raise HTTPException(503, "RAG engine still initializing")

    loop   = asyncio.get_event_loop()
    answer = await loop.run_in_executor(None, lambda: rag_engine.chat(req.message))
    return {"answer": answer}

@app.get("/rows")
def get_rows():
    if not hasattr(app.state, "csv_rows"):
        raise HTTPException(400, "No CSV uploaded")
    return {"rows": app.state.csv_rows[:100], "headers": app.state.csv_headers}
