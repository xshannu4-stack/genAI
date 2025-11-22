# frontend_ml_final.py
"""
Streamlit frontend for AutoFounder AI (Final updated UI + Full Roadmap)
- Imports run_pipeline from backend_ml
- Modern blue theme, clear sections, full Q1-Q4 roadmap
- Provides JSON + PPTX exports and a Full Report text download
"""
import streamlit as st
import json
import io
import pandas as pd
import matplotlib.pyplot as plt
from datetime import datetime
from pptx import Presentation
from pptx.util import Inches, Pt
import random

# import backend run_pipeline function
from backend_ml import run_pipeline

st.set_page_config(page_title="AutoFounder AI — Final", layout="wide", page_icon="🚀")

# ---------- UI defaults ----------
TRAITS = ["Visionary","Analytical","Creative","Technical","Strategic","Empathetic","Resilient"]
INDUSTRIES = ["Mixed","AI","FinTech","HealthTech","EdTech","Cybersecurity","E-commerce","Gaming","Agritech","Logistics"]
BUSINESS_TYPES = ["SaaS","Marketplace","Mobile App","API Platform","Analytics Tool","Automation System"]

def tam_chart(tam, sam, som):
    fig, ax = plt.subplots(figsize=(6,2.2))
    labels = ["TAM (B$)","SAM (B$)","SOM (B$)"]
    vals = [tam, sam, som]
    bars = ax.bar(labels, vals, color=["#0b63ff","#60a5fa","#a6d8ff"])
    ax.set_title("Market Size (B$)")
    for bar, v in zip(bars, vals):
        ax.text(bar.get_x()+bar.get_width()/2, v*0.9, f"{v:.1f}", ha='center', weight='bold')
    plt.tight_layout()
    return fig

def create_pitch_pptx(pitch_deck, title="Pitch Deck"):
    prs = Presentation()
    for slide in pitch_deck.get("slides", []):
        layout = prs.slide_layouts[1] if len(prs.slide_layouts)>1 else prs.slide_layouts[0]
        s = prs.slides.add_slide(layout)
        if s.shapes.title:
            s.shapes.title.text = slide.get("title","")
        try:
            body = s.placeholders[1].text_frame
            body.clear()
            for b in slide.get("bullets", []):
                p = body.add_paragraph()
                p.text = "• " + b
                p.level = 0
        except Exception:
            pass
    bio = io.BytesIO()
    prs.save(bio)
    bio.seek(0)
    return bio

# ---------- Sidebar ----------
st.sidebar.title("AutoFounder AI")
st.sidebar.markdown("Generate a professional startup blueprint")

founder_name = st.sidebar.text_input("Founder name", "Aryan Sharma")
trait = st.sidebar.selectbox("Founder trait", TRAITS, index=0)
industry = st.sidebar.selectbox("Industry", INDUSTRIES, index=0)
business_type = st.sidebar.selectbox("Business type", BUSINESS_TYPES, index=0)
generate = st.sidebar.button("🚀 Generate Startup")

uploaded = st.sidebar.file_uploader("Upload previous JSON (optional)", type=["json"])

# ---------- Main logic ----------
if generate:
    st.session_state["generated"] = True
    st.session_state["result"] = None
    try:
        res = run_pipeline(founder_name, trait, industry, business_type, k=8)
        st.session_state["result"] = res
    except Exception as e:
        # fallback to simple generator if anything crashes
        st.warning("Backend generation failed, using fallback templates. (" + str(e) + ")")
        # simple fallback: call run_pipeline with try/except inside backend handles fallback
        try:
            res = run_pipeline(founder_name, trait, industry, business_type, k=1)
            st.session_state["result"] = res
        except Exception as ee:
            st.error("Critical failure in backend. See logs: " + str(ee))
            st.stop()

elif uploaded:
    try:
        st.session_state["generated"] = True
        st.session_state["result"] = json.load(uploaded)
    except Exception:
        st.error("Uploaded JSON parse failed.")
        st.stop()

# ---------- Show output ----------
if st.session_state.get("generated", False):
    out = st.session_state.get("result")
    if not out:
        st.error("No result available.")
        st.stop()

    ui = out.get("ui_summary", out)  # support older shapes
    full_report = out.get("full_report", "")

    founder = ui.get("founder_profile", {})
    startup = ui.get("startup_idea", {})
    market = ui.get("market", {})
    deck = ui.get("pitch_deck", {})
    roadmap = ui.get("roadmap", {})
    memo = ui.get("investor_memo", {})

    # Header
    st.markdown("---")
    c1, c2 = st.columns([3,1])
    with c1:
        st.markdown(f"# 🚀 {startup.get('name','StartupName')}")
        st.markdown(f"**{startup.get('tagline','Tagline')}**")
        st.write(f"Founder: **{founder_name}** • Trait: **{trait}** • Industry: **{industry}**")
    with c2:
        colors = out.get("ui_summary", {}).get("branding", {}).get("colors", ["#0b63ff"])
        st.markdown(f"<div style='background:{colors[0]};padding:10px;border-radius:8px;color:#fff;font-weight:700;text-align:center'> {startup.get('uvp','Unique Value Proposition')} </div>", unsafe_allow_html=True)

    st.markdown("---")
    # KPIs
    k1, k2, k3, k4 = st.columns(4)
    try:
        tam_s = market.get("market_size", {}).get("TAM", "$0")
        sam_s = market.get("market_size", {}).get("SAM", "$0")
        som_s = market.get("market_size", {}).get("SOM", "$0")
        tam = float(str(tam_s).replace("$","").replace("B",""))
        sam = float(str(sam_s).replace("$","").replace("B",""))
        som = float(str(som_s).replace("$","").replace("B",""))
    except Exception:
        tam, sam, som = 20.0, 3.0, 0.3

    k1.metric("TAM (B$)", f"{tam:.1f}")
    k2.metric("SAM (B$)", f"{sam:.1f}")
    k3.metric("SOM (B$)", f"{som:.2f}")
    k4.metric("Competitors", f"{len(market.get('competitors', []))}")

    st.subheader("📈 Market Fundamentals")
    st.pyplot(tam_chart(tam, sam, som))
    st.write("**Competitors**")
    for c in market.get("competitors", []):
        st.write(f"- **{c.get('name','-')}** — {c.get('differentiator','-')}")
    st.write("**Moats:** " + ", ".join(market.get("moats", [])))
    st.write("**Go-to-market:** " + ", ".join(market.get("gtm", [])))

    # Founder profile
    st.markdown("---")
    st.subheader("👤 Founder Profile")
    for b in founder.get("bio", []):
        st.write("•", b)
    st.write("**Traits:**", ", ".join(founder.get("traits", [])))
    st.write("**Background:**", "; ".join(founder.get("background", [])))
    st.write("**Leadership style:**", founder.get("leadership_style","-"))
    st.info(founder.get("quote",""))

    # Startup deep dive
    st.markdown("---")
    st.subheader("💡 Problem & Solution")
    st.write("### Problem")
    st.write(startup.get("problem"))
    st.write("### Solution")
    st.write(startup.get("solution"))

    st.write("### Top Features")
    for f in startup.get("features", []):
        st.write("•", f)

    # Pitch deck preview
    st.markdown("---")
    st.subheader("📝 Pitch Deck Preview")
    for s in deck.get("slides", []):
        with st.expander(s.get("title","Slide")):
            for b in s.get("bullets", []):
                st.write("- " + b)
            st.write("Notes:", s.get("notes",""))

    # Roadmap
    st.markdown("---")
    st.subheader("🗺 Full 4-Quarter Roadmap")
    for q in roadmap.get("quarters", []):
        st.write(f"**{q.get('quarter','')}**")
        for m in q.get("milestones", []):
            st.write("- ", m.get("desc",""), "| KPI:", m.get("metric",""))

    # Investor memo & financials
    st.markdown("---")
    st.subheader("💰 Investor Memo & Financials")
    st.write("**Ask:**", memo.get("ask",""))
    st.write("**Unit Economics**")
    st.write("- CAC:", memo.get("CAC","-"), "| LTV:", memo.get("LTV","-"), "| Churn:", memo.get("churn","-"))
    st.write("**Use of funds:**")
    for u in memo.get("use_of_funds", ["Product","GTM","Hiring"]):
        st.write("- " + u)

    # Execution notes, hiring, and tactical items
    st.markdown("---")
    st.subheader("🧭 Execution & Hiring Plan")
    st.write("- Hire 1-2 founding engineers for Q1 (MVP).")
    st.write("- Hire a Product Designer and 1 Sales SDR in Q2 for pilots.")
    st.write("- Build CS & onboarding for retention in Q3.")
    st.write("- Add Head of BD and Finance for Q4 planning and investor diligence.")

    # Full report download (text)
    st.markdown("---")
    st.subheader("📥 Exports & Full Report")
    col1, col2, col3 = st.columns(3)
    with col1:
        json_bytes = json.dumps(out, indent=2).encode("utf-8")
        st.download_button("Download full JSON", data=json_bytes, file_name="startup_result_export.json", mime="application/json")
    with col2:
        summary_df = pd.DataFrame([{
            "startup_name": startup.get("name"),
            "tagline": startup.get("tagline"),
            "TAM": tam,
            "SAM": sam,
            "SOM": som
        }])
        st.download_button("Download CSV summary", data=summary_df.to_csv(index=False).encode("utf-8"), file_name="startup_summary.csv", mime="text/csv")
    with col3:
        if st.button("Generate & Download Pitch PPTX"):
            ppt = create_pitch_pptx(deck)
            st.download_button("Download PPTX", data=ppt, file_name=f"{startup.get('name','pitch')}.pptx", mime="application/vnd.openxmlformats-officedocument.presentationml.presentation")

    # Full long report (as text file export)
    st.markdown("---")
    st.subheader("📚 Full Detailed Report (DOCX-ready text)")
    st.write("You can download the full report (long-form) for submission (DOCX friendly).")
    rpt_bytes = full_report.encode("utf-8")
    st.download_button("Download Full Report (.txt)", data=rpt_bytes, file_name=f"{startup.get('name','report')}_full_report.txt", mime="text/plain")

    st.success("✅ Generation complete. Use the exports to include the detailed report in your submission.")

else:
    st.info("Enter founder details in the left panel and click 'Generate Startup' to create a detailed startup blueprint.")
