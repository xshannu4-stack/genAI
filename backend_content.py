# backend_content.py
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import random, re, math
from typing import List, Dict
import uvicorn

app = FastAPI(title="Content Designer-AI")

# allow Streamlit local UI
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["*"],
    allow_headers=["*"],
)

# ---------- request schemas ----------
class GenerateLevelRequest(BaseModel):
    topic: str
    tone: str = "informative"
    length: str = "short"
    variant: str = "C"
    target_audience: str = ""
    keywords: str = ""
    level: str = None

class GenerateAllRequest(BaseModel):
    topic: str
    tone: str = "informative"
    length: str = "long"
    variant: str = "C"
    target_audience: str = ""
    keywords: str = ""

class ScoreRequest(BaseModel):
    text: str

class IntroRequest(BaseModel):
    topic: str
    tone: str = "informative"
    target_audience: str = ""
    variant: str = "C"

# ---------- helper generators (local fallback) ----------
def simple_intro(topic, tone, target_audience, variant):
    # Topic base info dictionary (can be expanded anytime)
    BASE_INFO = {
        "music": "Music is a universal language made of rhythm, melody, and emotion. It influences mood, culture, and storytelling.",
        "sports": "Sports are physical competitive activities that build strength, teamwork, and excitement. They unite audiences and create global events.",
        "technology": "Technology is the science of tools and innovation that improve efficiency, communication, and problem-solving.",
        "fitness": "Fitness focuses on strength, endurance, and healthy lifestyle habits that improve wellbeing.",
        "gaming": "Gaming is an immersive digital entertainment medium involving strategy, skill, and virtual storytelling.",
    }

    # Pick topic description or fallback
    topic_desc = BASE_INFO.get(topic.lower().strip(), 
        f"{topic.capitalize()} is a dynamic field that shapes trends, creativity, and audience engagement.")

    intro = (
        f"Here’s a quick {tone} overview of **{topic}** for {target_audience or 'general audience'}. "
        f"{topic_desc} "
        f"This content flow uses Variant **{variant}**, designed to build structured levels from Hook → Outline → Body → Strategy."
    )

    viewer_capture = (
        "To capture viewers instantly, use a strong 3-second hook, emotional trigger, or curiosity gap. "
        "Your first line decides retention — keep it short, bold, and visually striking."
    )

    platform_behavior = (
        "TikTok prioritizes short vertical videos with fast engagement. "
        "Instagram boosts Reels and aesthetic carousels. "
        "Blogs reward long-form clarity, internal links, and SEO structure."
    )

    return {
        "intro": intro,
        "viewer_capture": viewer_capture,
        "platform_behavior": platform_behavior
    }


# small sentence splitter
def split_sentences(text):
    # naive sentence split
    s = re.split(r'(?<=[.!?])\s+', text.strip())
    s = [x.strip() for x in s if x.strip()]
    return s

# syllable estimator (naive)
def estimate_syllables(word):
    word = word.lower()
    word = re.sub(r'[^a-z]', '', word)
    if len(word) == 0:
        return 0
    # vowel groups heuristic
    vowels = "aeiouy"
    count = 0
    prev_v = False
    for ch in word:
        v = ch in vowels
        if v and not prev_v:
            count += 1
        prev_v = v
    # adjust
    if word.endswith("e"):
        count = max(1, count-1)
    if count == 0:
        count = 1
    return count

def flesch_reading_ease(words, sentences, syllables):
    # Flesch reading ease
    if sentences == 0 or words == 0:
        return None
    ASL = words / sentences
    ASW = syllables / words
    score = 206.835 - (1.015 * ASL) - (84.6 * ASW)
    return round(score, 2)

def flesch_kincaid_grade(words, sentences, syllables):
    if sentences == 0 or words == 0:
        return None
    ASL = words / sentences
    ASW = syllables / words
    grade = (0.39 * ASL) + (11.8 * ASW) - 15.59
    return round(grade, 2)

def smog_index(text):
    sentences = split_sentences(text)
    polysyllables = 0
    for s in sentences:
        for w in s.split():
            if estimate_syllables(w) >= 3:
                polysyllables += 1
    if len(sentences) >= 3:
        return round(1.043 * math.sqrt(polysyllables * (30/len(sentences))) + 3.1291, 2)
    return round(polysyllables, 2)

def score_text_local(text):
    sentences = split_sentences(text)
    words = re.findall(r"\w+", text)
    word_count = len(words)
    syllables = sum(estimate_syllables(w) for w in words)
    flesch = flesch_reading_ease(word_count, max(1,len(sentences)), syllables)
    fk = flesch_kincaid_grade(word_count, max(1,len(sentences)), syllables)
    smog = smog_index(text)
    # Dale-Chall simplified: proportion of difficult words (words not in common list). We'll approximate
    # Use a very small common-word list for approximation
    common = set(["the","and","to","of","a","in","is","it","you","that","i","for","on","with","as","are","this","be","have","at","or","by","from"])
    difficult = sum(1 for w in [w.lower() for w in words] if w not in common)
    dale_chall = round( (difficult/ max(1,word_count) ) * 100, 2 )
    return {
        "flesch_reading_ease": flesch,
        "flesch_kincaid_grade": fk,
        "smog_index": smog,
        "dale_chall_readability_score": dale_chall,
        "word_count": word_count
    }

# plagiarism / uniqueness (local): count unique sentences
def uniqueness_local(text):
    sents = split_sentences(text)
    total = len(sents)
    uniq = len(set([re.sub(r'\s+', ' ', s.strip().lower()) for s in sents if s.strip()]))
    pct = round((uniq / max(1,total)) * 100, 2)
    return {"unique_sentences": uniq, "total_sentences": total, "originality_pct": pct}

# ---------- enhanced level generator with meaningful templates ----------
LEVELS_ORDER = [
    "level1_hook","level2_where","level3_design","level4_hooks","level5_outline","level6_body","level7_strategy","level8_views"
]

# Templates for each level type (keyed by level suffix after 'levelX_')
LEVEL_TEMPLATES = {
    "hook": [
        "Kick off with a surprising fact: '{topic}' can boost engagement by 300% when tied to {keywords}. Here's how: Start with 'Did you know...?'",
        "Use a bold question to hook: 'What if {topic} changed your {target_audience} forever?' Dive into {keywords} right away.",
        "Emotional trigger opener: Imagine the thrill of {topic} – perfect for {target_audience}. {keywords} make it irresistible."
    ],
    "where": [
        "Ideal platforms: TikTok for quick {topic} clips targeting {target_audience}, using {keywords} in captions for viral reach.",
        "Instagram Reels shine for {topic} visuals – pair with Stories for {target_audience} interaction via {keywords} challenges.",
        "YouTube shorts or blogs for deeper {topic} dives, optimized for {target_audience} with {keywords} SEO tags."
    ],
    "design": [
        "Clean layout: Vertical format with bold {topic} headlines, {keywords} highlighted in neon for {target_audience} scroll-stop.",
        "Minimalist design: White space around {topic} elements, {keywords} as pull quotes to engage {target_audience}.",
        "Dynamic visuals: Animated {topic} graphics with {keywords} overlays, tailored for {target_audience} mobile viewing."
    ],
    "hooks": [
        "Variant 1: Curiosity hook – 'The secret {topic} hack {target_audience} ignore' featuring {keywords}.",
        "Variant 2: Story hook – 'How {topic} transformed my {target_audience} routine' with {keywords} tips.",
        "Variant 3: Listicle hook – '5 {keywords}-powered ways to master {topic} for {target_audience}'."
    ],
    "outline": [
        "Structure: Intro hook → 3 key {topic} points with {keywords} → Call to action for {target_audience}. Keep {length}.",
        "Bullet outline: - Problem in {topic}\n- {keywords} solution\n- Results for {target_audience}. {tone} tone throughout.",
        "Step-by-step: 1. Tease {topic}\n2. Explain {keywords}\n3. Apply to {target_audience}. Expand for {length}."
    ],
    "body": [
        "Core content: Dive into {topic} benefits – '{keywords}' drives {target_audience} loyalty. Example: [short para on topic]. {tone} and engaging.",
        "Expanded body: Break down {topic} into actionable steps. Incorporate {keywords} naturally for {target_audience}. Aim for {length} depth.",
        "Narrative body: Tell a {topic} story weaving in {keywords}, resonating with {target_audience} emotions in {tone} style."
    ],
    "strategy": [
        "Growth strategy: Post {topic} at peak {target_audience} times, A/B test {keywords} in titles for max reach.",
        "Engagement plan: Encourage shares on {topic} with {keywords} polls/questions. Track analytics for {target_audience} insights.",
        "Scaling tactic: Repurpose {topic} across platforms, optimizing {keywords} for SEO/algorithms targeting {target_audience}."
    ],
    "views": [
        "View booster: Collaborate on {topic} duets/challenges with {keywords} to explode {target_audience} visibility.",
        "Algorithm hack: Use trending {topic} sounds, tag {keywords}, post consistently for {target_audience} algorithm favor.",
        "Monetization angle: Gate premium {topic} tips behind {keywords} links, converting {target_audience} views to leads."
    ]
}

def generate_choices_for_level(level_key, topic, tone, variant, target_audience, keywords):
    # Extract level type (suffix after 'levelX_')
    level_type = level_key.split('_')[-1]
    
    # Get relevant templates for this level type
    templates = LEVEL_TEMPLATES.get(level_type, [
        f"Custom {level_type} idea for {topic}: Tailored for {target_audience} with {keywords}. {tone} approach in {variant} style.",
        f"Alternative {level_type}: Focus on {topic} core, integrate {keywords}, optimize for {target_audience}.",
        f"Pro {level_type} tip: Leverage {topic} trends via {keywords} for {target_audience} engagement."
    ])
    
    # Parse keywords if provided (split by comma)
    kw_list = [kw.strip() for kw in keywords.split(',')] if keywords else []
    
    choices = []
    for i in range(3):
        template = random.choice(templates)
        # Interpolate variables
        option_text = template.format(
            topic=topic,
            keywords=random.choice(kw_list) if kw_list else 'key elements',
            target_audience=target_audience or 'your audience',
            tone=tone,
            variant=variant,
            length="detailed" if "long" in level_key else "concise"  # Rough heuristic
        )
        explain = f"{variant} variant: {tone} tone, optimized for {target_audience or 'general'} with keywords like {', '.join(kw_list[:2]) if kw_list else 'core terms'}."
        choices.append({"option": option_text, "explain": explain})
    
    # Enhanced trending mock (more dynamic)
    trending = {
        "tiktok": [
            f"Trend: {topic} duets with #{random.choice(kw_list) if kw_list else 'viral'} audio",
            "Quick tip: 15s {topic} hooks using green screen + {keywords}"
        ],
        "instagram": [
            f"Reel idea: Carousel of {topic} steps with {keywords} stickers",
            "Story series: Poll {target_audience} on {topic} preferences"
        ]
    }
    
    return {"level": level_key, "choices": choices, "trending": trending}

# ---------- endpoints ----------
@app.post("/generate_intro")
async def generate_intro(req: IntroRequest):
    payload = simple_intro(req.topic, req.tone, req.target_audience, req.variant)
    return payload

@app.post("/generate_level")
async def generate_level(req: GenerateLevelRequest):
    level = req.level or random.choice(LEVELS_ORDER)
    payload = generate_choices_for_level(level, req.topic, req.tone, req.variant, req.target_audience, req.keywords)
    return payload

@app.post("/generate_all")
async def generate_all(req: GenerateAllRequest):
    out = {"levels": {}}
    for lvl in LEVELS_ORDER:
        out["levels"][lvl] = generate_choices_for_level(lvl, req.topic, req.tone, req.variant, req.target_audience, req.keywords)
    return out

@app.post("/score_text")
async def score_text(req: ScoreRequest):
    r = score_text_local(req.text)
    p = uniqueness_local(req.text)
    return {"readability": r, "plagiarism": p}

# small health route
@app.get("/health")
async def health():
    return {"status":"ok"}

if __name__ == "__main__":
    uvicorn.run("backend_content:app", host="0.0.0.0", port=8000, reload=True)