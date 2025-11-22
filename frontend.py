# frontend_streamlit.py
import streamlit as st
import requests, json, os
from pathlib import Path
from typing import Dict
BACKEND = os.getenv("CONTENT_BACKEND_URL", "http://127.0.0.1:8000")
ASSET_SOUND = Path("./assets/levelup.mp3")
st.set_page_config(page_title="Content Designer-AI", layout="wide", page_icon="🚀")
# inject CSS theme
page_css = """
<style>
:root{ --bg:#0f1113; --card:#111217; --muted:#9aa0a6; --gold:#D4AF37; --accent:#7B4BFF; }
html, body, .stApp { background: linear-gradient(180deg, #0b0c0d 0%, #0f1113 100%); color: #e7e7e7; }
.sidebar .sidebar-content { background: linear-gradient(180deg, rgba(10,10,10,0.85), rgba(20,20,20,0.85)); border-right: 1px solid rgba(255,255,255,0.02); }
.level-card { background: linear-gradient(180deg, rgba(255,255,255,0.01), rgba(255,255,255,0.0)); border:1px solid rgba(255,255,255,0.03); border-radius: 12px; padding:14px; margin-right: 10px; min-width: 160px; box-shadow:0 6px 30px rgba(0,0,0,0.6); }
.gold-pill { display:inline-block; background: linear-gradient(90deg, rgba(212,175,55,1) 0%, rgba(200,160,40,1) 100%); color:#081014; padding:6px 10px; border-radius:8px; font-weight:700;}
.xp-bar { height:14px; background: linear-gradient(90deg, rgba(30,30,30,0.6), rgba(20,20,20,0.6)); border-radius:10px; overflow:hidden; border:1px solid rgba(255,255,255,0.03); }
.xp-fill { height:100%; background: linear-gradient(90deg, rgba(212,175,55,1), rgba(123,75,255,0.9)); width:0%; border-radius:10px; transition: width 1.2s cubic-bezier(.2,.9,.25,1); box-shadow:0 6px 20px rgba(123,75,255,0.08); }
.level-box { background: var(--card); border-radius:10px; padding:16px; border:1px solid rgba(255,255,255,0.03); margin-bottom:20px;}
.small-muted { color: var(--muted); font-size:13px; }
.option-box { background: rgba(255,255,255,0.02); border-radius:8px; padding:10px; margin-bottom:8px; }
.gold-glow { box-shadow: 0 6px 30px rgba(212,175,55,0.12); border-left:4px solid var(--gold); padding-left:12px; }
</style>
"""
st.markdown(page_css, unsafe_allow_html=True)
# floating visuals
st.markdown("""
<div style="position:fixed;right:2%;top:12%;z-index:-2;opacity:0.08;">
  <img src="https://assets.codepen.io/162656/gradient-circle.png" style="width:420px;filter:blur(28px);"/>
</div>
""", unsafe_allow_html=True)
# Sidebar controls
st.sidebar.title("🎮 ContentQuest Controls")
topic = st.sidebar.text_input("Topic", "music")
tone = st.sidebar.selectbox("Tone", ["informative","creative","fun","serious"], index=0)
length = st.sidebar.selectbox("Length", ["short","long"], index=1)
target_audience = st.sidebar.text_input("Audience (optional)", "social media")
keywords = st.sidebar.text_input("Keywords (comma-separated)", "AI, product-market fit")
variant = st.sidebar.radio("Variant (style)", ["A","B","C"], index=2, help="A=Pro Clean, B=Creative hooks & emoji, C=Viral/TikTok style (social)")
st.sidebar.markdown("---")
st.sidebar.markdown("Variant A — Pro clean\n\nVariant B — Creative hooks\n\nVariant C — Viral / TikTok (short)")
generate_btn = st.sidebar.button("🚀 Generate & Level Up")
# session state boot
if "levels" not in st.session_state: st.session_state["levels"] = {}
if "unlocked" not in st.session_state: st.session_state["unlocked"] = []
if "xp" not in st.session_state: st.session_state["xp"] = 0
if "intro" not in st.session_state: st.session_state["intro"] = {}
# helpers
def post(endpoint: str, payload: dict):
    url = f"{BACKEND.rstrip('/')}/{endpoint.lstrip('/')}"
    try:
        r = requests.post(url, json=payload, timeout=15)
        r.raise_for_status()
        return r.json()
    except Exception as e:
        st.error(f"Backend error: {e}")
        return None
LEVELS = [
    ("level1_hook","Level 1 — Hook"),
    ("level2_where","Level 2 — Where to use"),
    ("level3_design","Level 3 — Design"),
    ("level4_hooks","Level 4 — Hook Variants"),
    ("level5_outline","Level 5 — Outline"),
    ("level6_body","Level 6 — Full Body"),
    ("level7_strategy","Level 7 — Strategy"),
    ("level8_views","Level 8 — How to Get Views")
]
# header
c1,c2 = st.columns([3,1])
with c1:
    st.title("🚀 Content Designer-AI")
    st.markdown(f"**Topic:** `{topic}` • **Variant:** {variant} • **Audience:** {target_audience}")
with c2:
    st.markdown("<div class='gold-pill'>ContentQuest</div>", unsafe_allow_html=True)
st.markdown("---")
# Intro generation section
if not st.session_state["intro"]:
    intro_payload = {"topic": topic, "tone": tone, "target_audience": target_audience, "variant": variant}
    intro_resp = post("generate_intro", intro_payload)
    if intro_resp:
        st.session_state["intro"] = intro_resp
intro = st.session_state.get("intro", {})
st.markdown("### 🔎 Quick Brief")
st.markdown(intro.get("intro","(no intro yet)"))
st.markdown("**How to capture viewers:**")
st.markdown(intro.get("viewer_capture","—"))
st.markdown("**Platform behavior:**")
st.markdown(intro.get("platform_behavior","—"))
st.markdown("---")
# XP bar
xp_total = 100 * len(LEVELS)
fill_pct = int((st.session_state["xp"] / xp_total) * 100) if xp_total>0 else 0
st.text(f"XP: {st.session_state['xp']} / {xp_total}")
st.markdown(f"<div class='xp-bar'><div class='xp-fill' style='width:{fill_pct}%;'></div></div>", unsafe_allow_html=True)
st.markdown("---")
# top level cards
cols = st.columns(len(LEVELS))
for i,(k,label) in enumerate(LEVELS):
    unlocked = k in st.session_state["unlocked"]
    with cols[i]:
        st.markdown(f"<div class='level-card gold-glow' style='opacity:{1 if unlocked else 0.6};'><strong>{label}</strong><div class='small-muted'>{'Unlocked' if unlocked else 'Locked'}</div></div>", unsafe_allow_html=True)
st.markdown("---")
# global generate_all handler
if generate_btn:
    with st.spinner("Generating all levels (this may take a few seconds)..."):
        payload = {"topic": topic, "tone": tone, "length": length, "variant": variant, "target_audience": target_audience, "keywords": keywords}
        resp = post("generate_all", payload)
        if resp and "levels" in resp:
            for k,v in resp["levels"].items():
                st.session_state["levels"][k] = v
                if k not in st.session_state["unlocked"]:
                    st.session_state["unlocked"].append(k)
                    st.session_state["xp"] += 100
        else:
            st.error("Failed to generate all levels.")
# render level expanders
for lvl_key, lvl_label in LEVELS:
    lvl_data = st.session_state["levels"].get(lvl_key, None)
    unlocked = lvl_key in st.session_state["unlocked"]
    with st.expander(lvl_label, expanded=unlocked):
        colA, colB = st.columns([3,1])
        with colA:
            if not lvl_data:
                st.info("Level not generated yet. Use the left panel 'Generate & Level Up' to produce all levels, or click Generate here.")
                if st.button(f"Generate {lvl_label}", key=f"gen_{lvl_key}"):
                    payload = {"topic":topic,"tone":tone,"length":length,"variant":variant,"target_audience":target_audience,"keywords":keywords,"level":lvl_key}
                    resp = post("generate_level", payload)
                    if resp:
                        st.session_state["levels"][lvl_key] = resp
                        if lvl_key not in st.session_state["unlocked"]:
                            st.session_state["unlocked"].append(lvl_key)
                            st.session_state["xp"] += 100
            else:
                # show three options (readable, not JSON)
                choices = lvl_data.get("choices", [])
                for i,ch in enumerate(choices, start=1):
                    st.markdown(f"<div class='option-box'><strong>Option {i}</strong>: {ch.get('option')}</div>", unsafe_allow_html=True)
                    st.caption(ch.get("explain",""))
                # customization box (saved into session)
                cust_key = f"custom_{lvl_key}"
                default_text = st.session_state.get(cust_key, "")
                new_cust = st.text_area("Customize this level (edit and Save)", value=default_text, key=f"ta_{lvl_key}", height=120)
                if st.button("Save customization", key=f"save_{lvl_key}"):
                    st.session_state[cust_key] = new_cust
                    st.success("Saved.")
        with colB:
            tr = (lvl_data.get("trending") if lvl_data else {})
            st.markdown("**Trending ideas**")
            st.write("- TikTok:", ", ".join(tr.get("tiktok",[]) if tr else ["—"]))
            st.write("- Instagram:", ", ".join(tr.get("instagram",[]) if tr else ["—"]))
            if st.button("Regenerate this level (AI)", key=f"regen_{lvl_key}"):
                payload = {"topic":topic,"tone":tone,"length":length,"variant":variant,"target_audience":target_audience,"keywords":keywords,"level":lvl_key}
                resp = post("generate_level", payload)
                if resp:
                    st.session_state["levels"][lvl_key] = resp
                    if lvl_key not in st.session_state["unlocked"]:
                        st.session_state["unlocked"].append(lvl_key)
                        st.session_state["xp"] += 100
st.markdown("---")
# compile final
st.header("🏁 Compile & Quality Check")
if st.button("Compile final content and run quality checks"):
    compiled = []
    for k,_ in LEVELS:
        t = st.session_state.get(f"custom_{k}", None)
        if not t:
            lvl = st.session_state["levels"].get(k, {})
            if lvl and lvl.get("choices"):
                t = lvl["choices"][0]["option"]
            else:
                t = f"(No content for {k})"
        compiled.append((k,t))
    full_text = "\n\n".join([t for _,t in compiled])
    st.subheader("Final compiled reading (human-friendly)")
    for k,t in compiled:
        st.markdown(f"**{k}** — {t}")
    # call scoring endpoint
    with st.spinner("Scoring readability & uniqueness..."):
        resp = post("score_text", {"text": full_text})
        if resp:
            st.subheader("🔬 Readability & Originality Report")
            r = resp.get("readability", {})
            p = resp.get("plagiarism", {})
            st.write("**Readability**")
            st.write(f"- Flesch reading ease: {r.get('flesch_reading_ease')}")
            st.write(f"- Flesch-Kincaid grade: {r.get('flesch_kincaid_grade')}")
            st.write(f"- SMOG index: {r.get('smog_index')}")
            st.write(f"- Dale-Chall (approx): {r.get('dale_chall_readability_score')}")
            st.write(f"- Word count: {r.get('word_count')}")
            st.write("**Originality / Plagiarism (local check)**")
            st.write(f"- Unique sentences: {p.get('unique_sentences')} / {p.get('total_sentences')}")
            st.write(f"- Originality %: {p.get('originality_pct')}%")
            # exports
            st.download_button("Download final TXT", data=full_text, file_name=f"{topic}_final.txt")
            st.download_button("Download full JSON report", data=json.dumps({"compiled":compiled,"readability":r,"plagiarism":p}, indent=2), file_name=f"{topic}_report.json")
        else:
            st.error("Scoring failed.")
st.markdown("<div class='small-muted'>Tip: Variant C is optimized for short social posts; Variant A for long-form blog copy.</div>", unsafe_allow_html=True)