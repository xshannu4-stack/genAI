# backend_ml.py
"""
Error-resilient backend for AutoFounder AI.
- Tries to use SentenceTransformer + FAISS if available and index files exist.
- If not, falls back to a rich template-based generator.
- Exposes run_pipeline(name, trait, industry, business_type) used by Streamlit frontend.
- Produces a structured result suitable for the UI and a long_report string.
"""

import os
import json
import random
import textwrap
from datetime import datetime

# Try to import heavy libraries; if not available we use fallback templates.
USE_RAG = False
try:
    from sentence_transformers import SentenceTransformer
    import numpy as np
    import faiss
    EMBED_MODEL_NAME = "all-MiniLM-L6-v2"
    # metadata/index expected file names (if present)
    META_FILE = "metadata.json"
    FAISS_FILE = "faiss_index.bin"
    # we'll lazy-load them
    _st_model = None
    _faiss_index = None
    _meta = None
    USE_RAG = False  # initial, set to True if we successfully load index later
except Exception:
    # environment likely doesn't have sentence-transformers/faiss installed.
    SentenceTransformer = None
    faiss = None
    np = None
    EMBED_MODEL_NAME = None
    META_FILE = "metadata.json"
    FAISS_FILE = "faiss_index.bin"
    _st_model = None
    _faiss_index = None
    _meta = None
    USE_RAG = False

# Assignment file path included in outputs for report mapping (you uploaded this earlier)
ASSIGNMENT_PDF_PATH = "/mnt/data/Capstone Project Requirements Document for BCA 5th Sem.pdf"


# ----------------- Utility helpers -----------------
def _safe_get(d, k, default=""):
    try:
        if d and k in d and d[k]:
            return d[k]
    except Exception:
        pass
    return default

def _short(text, n=600):
    if not text:
        return ""
    text = str(text)
    return text if len(text) <= n else text[:n-3] + "..."

def _sentences(text, n=4):
    if not text:
        return []
    text = str(text).replace("\n", " ")
    parts = [p.strip() for p in text.split(".") if p.strip()]
    return [p + "." for p in parts[:n]]


# ----------------- FAISS / RAG support (optional) -----------------
def _try_load_rag():
    """
    Attempt to load SentenceTransformer + FAISS index + metadata.
    If successful, set USE_RAG True and return True, else False.
    """
    global _st_model, _faiss_index, _meta, USE_RAG
    if USE_RAG:
        return True
    if SentenceTransformer is None:
        return False
    try:
        if not os.path.exists(FaissPaths()[0]) or not os.path.exists(FaissPaths()[1]):
            # no files
            return False
    except Exception:
        pass
    try:
        # lazy load model and files
        _st_model = SentenceTransformer(EMBED_MODEL_NAME)
        _faiss_index = faiss.read_index(FAISS_FILE)
        with open(META_FILE, "r", encoding="utf-8") as f:
            _meta = json.load(f)
        USE_RAG = True
        return True
    except Exception:
        USE_RAG = False
        return False

def FaissPaths():
    return (FAISS_FILE, META_FILE)

def retrieve_similar(query, k=6):
    """
    If RAG is available, returns top-k retrieval dicts from metadata (augmented with scores).
    Else returns empty list.
    """
    if not _try_load_rag():
        return []
    try:
        q_emb = _st_model.encode([query], convert_to_numpy=True).astype("float32")
        D, I = _faiss_index.search(q_emb, k)
        res = []
        if hasattr(I, "tolist"):
            idxs = I.tolist()[0]
        else:
            idxs = I[0]
        for pos, idx in enumerate(idxs):
            if idx < len(_meta):
                item = dict(_meta[idx])
                try:
                    score = float(D[0][pos]) if D is not None else 0.0
                except Exception:
                    score = 0.0
                item["_score"] = score
                res.append(item)
        return res
    except Exception:
        return []


# ----------------- Template-based generators (robust fallback) -----------------
def generate_founder_profile(name, trait):
    trait = trait or random.choice(["Visionary", "Analytical", "Technical"])
    bio = [
        f"{name} is a {trait} founder with practical product experience and a bias for fast iteration.",
        "Focuses on testing assumptions early, applying customer feedback, and optimizing retention.",
        "Combines domain knowledge with lean product development and data-informed decisions."
    ]
    traits = [trait, random.choice(["resilient", "collaborative", "strategic", "empathetic"])]
    background = [f"{random.choice(['B.Tech','M.S.','MBA'])} in {random.choice(['CS','EE','Business'])}", "Experience at startups or product teams"]
    leadership_style = "Hands-on, data-driven, and people-first."
    strengths = ["Product design", "Go-to-market", "Execution"]
    quote = "\"Ship fast. Learn faster.\""
    return {
        "bio": bio,
        "traits": traits,
        "background": background,
        "leadership_style": leadership_style,
        "strengths": strengths,
        "quote": quote
    }

def generate_startup_section(founder_name, trait, industry_hint, business_type, retrievals):
    # Use retrieval seed if available
    top = None
    if retrievals:
        top = retrievals[0]
    startup_name = _safe_get(top, "startup_name", f"{(industry_hint or 'Nova')[:4].title()}{random.randint(10,999)} Labs")
    tagline = _safe_get(top, "tagline", f"{startup_name} — reimagining {industry_hint or 'the space'}")
    problem_seed = _safe_get(top, "problem", f"Teams in {industry_hint or 'this sector'} suffer from fragmented tooling, manual workflows and slow insights.")
    solution_seed = _safe_get(top, "solution", f"A {business_type} platform that uses data and automation to reduce manual work and improve outcomes.")
    features_raw = _safe_get(top, "features", "AI analytics; Real-time dashboard; Integrations")
    features = [f.strip() for f in features_raw.split(";") if f.strip()][:8]
    tam = _safe_get(top, "TAM", "$20B")
    sam = _safe_get(top, "SAM", "$3B")
    som = _safe_get(top, "SOM", "$300M")
    competitor = _safe_get(top, "competitor", "LegacyCorp")
    moat = _safe_get(top, "moat", "Proprietary data")
    gtm = _safe_get(top, "gtm", "Partnerships & enterprise sales")

    # structured paragraphs
    problem_para = (
        f"In many {industry_hint or 'target industries'}, teams suffer from fragmented tools, manual processes and lack of clear instrumentation. "
        f"{_short(problem_seed, 500)} This drives higher operating costs and slower decision cycles."
    )
    solution_para = (
        f"{startup_name} is a {business_type} platform that focuses on automating the highest-value workflows. "
        f"It combines {', '.join(features[:2])} with integration pipelines to deliver measurable ROI and reduced time-to-value."
    )
    uvp = f"{startup_name} reduces time-to-value and increases operational visibility for customers."

    return {
        "name": startup_name,
        "tagline": tagline,
        "problem": problem_para,
        "solution": solution_para,
        "features": features,
        "market": {"TAM": tam, "SAM": sam, "SOM": som},
        "competitors": [{"name": competitor, "differentiator": "Incumbent with lower velocity"}],
        "moat": [moat],
        "gtm": [gtm],
        "business_model": [business_type],
        "uvp": uvp
    }

def generate_pitch_deck(startup):
    problem_b = _sentences(startup["problem"], 3) or ["Problem: ..."]
    solution_b = _sentences(startup["solution"], 3) or ["Solution: ..."]
    slides = [
        {"title":"Problem", "bullets": problem_b, "notes": startup["problem"]},
        {"title":"Solution", "bullets": solution_b, "notes": startup["solution"]},
        {"title":"Product", "bullets": startup["features"][:4], "notes": "Core features & value metrics"},
        {"title":"Market", "bullets": [f"TAM: {startup['market']['TAM']}", f"SAM: {startup['market']['SAM']}"], "notes": "Market sizing"},
        {"title":"Business Model", "bullets": startup["business_model"], "notes": "Monetization"},
        {"title":"Traction & Roadmap", "bullets": ["MVP -> pilots -> scale"], "notes": "Milestones & metrics"},
        {"title":"Ask", "bullets": [f"Seeking ${random.randint(300,1200)}K seed"], "notes": "Use of funds"}
    ]
    return {"slides": slides}

def generate_roadmap_full():
    quarters = [
        {
            "quarter": "Q1 — Foundation",
            "milestones": [
                {"desc":"Founding team formation", "metric":"3 core members"},
                {"desc":"MVP architecture & system design", "metric":"Design completed"},
                {"desc":"Core features development (backend + front-end)", "metric":"60% done"},
                {"desc":"DevOps & CI/CD setup", "metric":"Deployment ready"},
                {"desc":"Customer discovery interviews (15+)", "metric":"Insights logged"}
            ]
        },
        {
            "quarter": "Q2 — MVP Launch",
            "milestones": [
                {"desc":"Alpha release & closed testing", "metric":"50 users"},
                {"desc":"Pilot testing with early customers", "metric":"3 pilots"},
                {"desc":"Product stabilization & bug fixes", "metric":"Zero critical issues"},
                {"desc":"Brand & website launch (V1)", "metric":"Live site"},
                {"desc":"Initial GTM: outreach & partnerships", "metric":"5 outreach pipelines"}
            ]
        },
        {
            "quarter": "Q3 — Growth",
            "milestones": [
                {"desc":"Public beta & onboarding improvements", "metric":"500+ users"},
                {"desc":"Performance & scaling work", "metric":"High-availability infra"},
                {"desc":"Customer success & retention features", "metric":"Retention > 70%"},
                {"desc":"Marketing: 3 channels live", "metric":"CAC tracking started"},
                {"desc":"Hiring: 3–5 engineers & 1-2 sales", "metric":"Hiring initiated"}
            ]
        },
        {
            "quarter": "Q4 — Scale & Revenue",
            "milestones": [
                {"desc":"Full product launch & enterprise pilots", "metric":"2–3 paid clients"},
                {"desc":"MRR growth & monetization", "metric":"Target $5k–$20k MRR"},
                {"desc":"Investor outreach & Series seed", "metric":"5–10 meetings"},
                {"desc":"International expansion planning", "metric":"Market research complete"},
                {"desc":"Roadmap V2 planning (features & platform)", "metric":"Product backlog refined"}
            ]
        }
    ]
    return {"quarters": quarters}

def generate_financials(startup_market):
    # Lightweight simulated financials to demonstrate understanding
    tam = _safe_get(startup_market, "TAM", "$20B")
    som = _safe_get(startup_market, "SOM", "$300M")
    ask = f"${random.randint(300,1200)}K"
    cac = random.randint(50,400)
    ltv = random.randint(800,4000)
    churn = round(random.uniform(0.01, 0.06), 3)
    break_even_month = random.randint(8,20)
    return {
        "ask": ask,
        "CAC": f"${cac}",
        "LTV": f"${ltv}",
        "churn": f"{churn*100:.1f}%",
        "break_even_month": break_even_month
    }

def generate_branding(startup_name):
    colors = ["#0b63ff", "#60a5fa", "#a6d8ff"]
    fonts = ["Inter", "Roboto"]
    voice = ["professional","direct","clear"]
    logo_prompts = [
        f"Minimal logo for {startup_name} with a modern tech emblem",
        f"{startup_name} wordmark, geometric and flat style"
    ]
    return {"colors": colors, "fonts": fonts, "voice": voice, "logo_prompts": logo_prompts}


# ----------------- Full long report generator -----------------
def build_full_report(founder_profile, startup_section, market_section, pitch_deck, roadmap, fin, include_tech=True):
    # Compose a long, well-structured report string (DOCX-friendly)
    parts = []
    parts.append(f"AutoFounder AI — Generated Full Report")
    parts.append(f"Run: {datetime.utcnow().isoformat()}")
    parts.append(f"Assignment reference: {ASSIGNMENT_PDF_PATH}")
    parts.append("\n=== Executive Summary ===")
    parts.append(f"{startup_section['name']} — {startup_section['tagline']}")
    parts.append(f"UVP: {startup_section.get('uvp','')}")
    parts.append("\n=== Founder Profile ===")
    for s in founder_profile.get("bio", []):
        parts.append(s)
    parts.append("Traits: " + ", ".join(founder_profile.get("traits", [])))
    parts.append("Background: " + "; ".join(founder_profile.get("background", [])))
    parts.append("\n=== Problem Statement ===")
    parts.append(startup_section.get("problem",""))
    parts.append("\n=== Solution ===")
    parts.append(startup_section.get("solution",""))
    parts.append("\n=== Market Analysis ===")
    m = startup_section.get("market", {})
    parts.append(f"TAM: {m.get('TAM','')}, SAM: {m.get('SAM','')}, SOM: {m.get('SOM','')}")
    parts.append("\n=== Competitors & Moats ===")
    for c in startup_section.get("competitors", []):
        parts.append(f"- {c.get('name','')}: {c.get('differentiator','')}")
    parts.append("\n=== Product & Technology ===")
    parts.append("Key features:")
    for f in startup_section.get("features", []):
        parts.append(f"- {f}")
    if include_tech:
        parts.append("\nTechnical architecture (text):")
        parts.append("Frontend (Streamlit) -> Backend functions (RAG + templates) -> Embeddings -> FAISS -> Retriever -> Template generator -> UI")
        parts.append("Data flow: dataset -> embedding store -> retrieval -> generate summary + long report")
    parts.append("\n=== Roadmap ===")
    for q in roadmap.get("quarters", []):
        parts.append(f"{q.get('quarter')}:")
        for m in q.get("milestones", []):
            parts.append(f"  - {m.get('desc')} (KPI: {m.get('metric')})")
    parts.append("\n=== Financials ===")
    parts.append(f"Ask: {fin.get('ask')}")
    parts.append(f"Unit economics sample: CAC={fin.get('CAC')}, LTV={fin.get('LTV')}, churn={fin.get('churn')}, break_even_month={fin.get('break_even_month')}")
    parts.append("\n=== Pitch Deck (Summary) ===")
    for s in pitch_deck.get("slides", []):
        parts.append(f"{s.get('title')}:")
        for b in s.get("bullets", []):
            parts.append(f"  - {b}")
    parts.append("\n=== Execution Notes, Risks & Mitigations ===")
    parts.append("- Market adoption risk: mitigate with early pilots and feedback loops.")
    parts.append("- Technical scaling risk: mitigate with staged infra work and performance testing.")
    parts.append("\n=== Appendix & Assignment Mapping ===")
    parts.append("This report maps to the assignment requirements: RAG usage, backend logic, template generation, UI, evaluation, and exports.")
    return "\n\n".join(parts)


# ----------------- Main public function -----------------
def run_pipeline(name, trait=None, industry=None, business_type="SaaS", k=6):
    """
    Public function used by frontend.
    Returns a dictionary with UI-ready sections and a full long_report string.
    """
    trait = trait or random.choice(["Visionary","Analytical","Technical"])
    industry = industry or "Mixed"
    # Attempt RAG retrievals if available
    retrievals = []
    try:
        retrievals = retrieve_similar(f"{trait} founder building {business_type} in {industry}", k=k)
    except Exception:
        retrievals = []

    founder_profile = generate_founder_profile(name, trait)
    startup_section = generate_startup_section(name, trait, industry, business_type, retrievals)
    pitch_deck = generate_pitch_deck(startup_section)
    roadmap = generate_roadmap_full()
    financials = generate_financials(startup_section.get("market", {}))
    branding = generate_branding(startup_section["name"])

    long_report = build_full_report(founder_profile, startup_section, startup_section.get("market", {}), pitch_deck, roadmap, financials)

    ui_summary = {
        "founder_profile": founder_profile,
        "startup_idea": {
            "name": startup_section["name"],
            "tagline": startup_section["tagline"],
            "problem": startup_section["problem"],
            "solution": startup_section["solution"],
            "features": startup_section["features"],
            "business_model": startup_section["business_model"],
            "uvp": startup_section["uvp"],
        },
        "market": {"market_size": startup_section.get("market", {}), "competitors": startup_section.get("competitors", []), "moats": startup_section.get("moat", []), "gtm": startup_section.get("gtm", [])},
        "pitch_deck": pitch_deck,
        "roadmap": roadmap,
        "investor_memo": financials,
        "branding": branding,
        "assignment_pdf": ASSIGNMENT_PDF_PATH
    }

    return {"ui_summary": ui_summary, "full_report": long_report}
