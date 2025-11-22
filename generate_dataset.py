# generate_dataset.py
import csv
import random
import uuid

FOUNDERS = ["visionary","analytical","empathetic","risk_taker","technical","creative","business_minded","curious","resilient","structured"]
INDUSTRIES = ["FinTech","HealthTech","EdTech","Green Energy","AI Tools","E-commerce","Logistics","Social Media","Gaming","Agritech"]
PROBLEM_TEMPLATES = [
    "Legacy systems cause inefficiencies in {industry} operations.",
    "High costs and low accessibility for {industry} services.",
    "Users lack personalized experiences in {industry}.",
    "Data fragmentation prevents effective decision-making in {industry}.",
    "Manual processes create bottlenecks across {industry}.",
]
SOLUTION_TEMPLATES = [
    "A SaaS platform that automates and optimizes workflows using AI.",
    "A marketplace connecting providers and consumers with dynamic pricing.",
    "An on-device intelligence layer that personalizes services.",
    "A low-cost modular hardware-software stack that scales.",
    "A secure data integration and analytics platform for real-time insights.",
]
BUSINESS_MODELS = ["SaaS","Marketplace","Subscription","Freemium","B2B Licensing","Transaction Fee","Hardware+Service"]
COMPETITORS = {
    "FinTech":["Stripe","Paytm","Razorpay"],
    "HealthTech":["Practo","1mg","HealthKart"],
    "EdTech":["Byju's","Coursera","Udemy"],
    "Green Energy":["Tesla","Sonnen","Ørsted"],
    "AI Tools":["OpenAI","Cohere","Hugging Face"],
    "E-commerce":["Amazon","Flipkart","Shopify"],
    "Logistics":["Delhivery","Shiprocket","DHL"],
    "Social Media":["Twitter","Instagram","Snap"],
    "Gaming":["Riot","Valve","Epic"],
    "Agritech":["CropIn","Ninjacart","AgroStar"]
}

def random_market_size(ind):
    base = random.uniform(0.5, 50.0)
    tam = f"${base*10:.1f}B"
    sam = f"${base*2:.1f}B"
    som = f"${base*0.2:.1f}B"
    return tam, sam, som

def generate_row(i):
    founder_trait = random.choice(FOUNDERS)
    industry = random.choice(INDUSTRIES)
    problem = random.choice(PROBLEM_TEMPLATES).format(industry=industry)
    solution = random.choice(SOLUTION_TEMPLATES)
    name = f"{industry[:3].upper()}{str(i).zfill(3)} Labs"
    tagline = f"{name} - {random.choice(['redefining','transforming','democratizing','simplifying'])} {industry} for everyone"
    business_model = random.choice(BUSINESS_MODELS)
    features = "; ".join(random.sample([
        "AI-driven analytics","Real-time dashboards","Low-code integration",
        "Offline-first mode","Edge deployment","ML-driven recommendations",
        "Multi-tenant SaaS","Automated billing","One-click deploy","Secure data pipes"
    ], 4))
    tam, sam, som = random_market_size(industry)
    competitor = random.choice(COMPETITORS[industry])
    moat = random.choice(["Proprietary data", "Network effect", "Low-cost ops", "Hardware integration", "Regulatory moat"])
    gtm = random.choice(["Partnerships", "Direct Sales", "Community-led growth", "Marketplaces", "Channel partners"])
    roadmap = "; ".join([
        "MVP (Q1)", "Pilot with 3 customers (Q2)", "Scale to 50 customers (Q3)", "Expand internationally (Q4)"])
    investor_notes = f"Initial ask: ${random.randint(200,2000)}K. Key metrics: CAC <$ {random.randint(20,200)}, LTV > ${random.randint(500,5000)}"
    return {
        "id": str(uuid.uuid4()),
        "founder_trait": founder_trait,
        "industry": industry,
        "startup_name": name,
        "tagline": tagline,
        "problem": problem,
        "solution": solution,
        "business_model": business_model,
        "features": features,
        "TAM": tam, "SAM": sam, "SOM": som,
        "competitor": competitor,
        "moat": moat,
        "gtm": gtm,
        "roadmap": roadmap,
        "investor_notes": investor_notes
    }

def main(rows=300):
    rows = int(rows)
    fname = "autofounder_dataset.csv"
    keys = ["id","founder_trait","industry","startup_name","tagline","problem","solution","business_model","features","TAM","SAM","SOM","competitor","moat","gtm","roadmap","investor_notes"]
    with open(fname, "w", newline='', encoding='utf-8') as f:
        writer = csv.DictWriter(f, fieldnames=keys)
        writer.writeheader()
        for i in range(rows):
            writer.writerow(generate_row(i+1))
    print(f"Saved {rows} rows to {fname}")

if __name__ == "__main__":
    main(300)
