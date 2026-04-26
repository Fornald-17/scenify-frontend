import json
import os
from sentence_transformers import SentenceTransformer, util

# load embedding model (fast + good)
model = SentenceTransformer("all-MiniLM-L6-v2")

CACHE_FILE = "cache.json"
SIMILARITY_THRESHOLD = 0.75

# load cache
if os.path.exists(CACHE_FILE):
    with open(CACHE_FILE, "r") as f:
        cache_data = json.load(f)
else:
    cache_data = []


def save_cache():
    with open(CACHE_FILE, "w") as f:
        json.dump(cache_data, f, indent=2)


def get_cached_query(text):
    if not cache_data:
        return None

    text_embedding = model.encode(text, convert_to_tensor=True)

    best_score = 0
    best_query = None

    for item in cache_data:
        cached_embedding = item["embedding"]

        score = util.cos_sim(
            text_embedding,
            cached_embedding
        ).item()

        if score > best_score:
            best_score = score
            best_query = item["query"]

    if best_score >= SIMILARITY_THRESHOLD:
        print(f"[CACHE HIT] score={best_score:.2f}")
        return best_query

    return None


def add_to_cache(text, query):
    embedding = model.encode(text, convert_to_tensor=True)

    cache_data.append({
        "text": text,
        "query": query,
        "embedding": embedding.tolist()  # store as list for JSON
    })

    save_cache()