# backend_api.py
import uvicorn
from fastapi import FastAPI
from pydantic import BaseModel
from backend_ml import run_pipeline   # your existing ML RAG module

app = FastAPI(title="AutoFounder AI Backend",
              description="ML + RAG powered Startup Generator API",
              version="1.0.0")

# ---------- Input model ----------
class StartupRequest(BaseModel):
    founder_name: str
    founder_trait: str | None = None
    industry_hint: str | None = None


# ---------- Root check ----------
@app.get("/")
def home():
    return {
        "status": "running",
        "message": "AutoFounder AI Backend is live 🚀",
        "endpoints": ["/generate_startup"]
    }


# ---------- Main API ----------
@app.post("/generate_startup")
def generate_startup(req: StartupRequest):
    try:
        result = run_pipeline(
            founder_name=req.founder_name,
            founder_trait=req.founder_trait,
            industry_hint=req.industry_hint
        )
        return {"success": True, "data": result}

    except Exception as e:
        return {"success": False, "error": str(e)}


# ---------- Run server ----------
if __name__ == "__main__":
    uvicorn.run("backend_api:app", host="127.0.0.1", port=8000, reload=True)

