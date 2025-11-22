# build_index.py
import pandas as pd
from sentence_transformers import SentenceTransformer
import numpy as np
import faiss
import json

MODEL = "all-MiniLM-L6-v2"  # small and fast; runs on CPU

def main(dataset_csv="autofounder_dataset.csv"):
    df = pd.read_csv(dataset_csv)
    texts = (df["startup_name"].fillna("") + " | " + df["tagline"].fillna("") + " | " + df["problem"].fillna("") + " | " + df["solution"].fillna("")).tolist()
    model = SentenceTransformer(MODEL)
    embeddings = model.encode(texts, show_progress_bar=True, convert_to_numpy=True)
    d = embeddings.shape[1]
    index = faiss.IndexFlatL2(d)
    index.add(embeddings)
    faiss.write_index(index, "faiss_index.bin")
    # store metadata
    meta = df.to_dict(orient="records")
    with open("metadata.json","w", encoding='utf-8') as f:
        json.dump(meta, f, indent=2, ensure_ascii=False)
    print("Index built: faiss_index.bin and metadata.json")

if __name__=="__main__":
    main()
