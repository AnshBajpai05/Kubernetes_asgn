from flask import Flask, request, jsonify
import json, os
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import linear_kernel
import numpy as np

app = Flask(__name__)
DATA_FILE = os.path.join(os.path.dirname(__file__), "sample_products.json")

with open(DATA_FILE, "r", encoding="utf-8") as f:
    PRODUCTS = json.load(f)

CORPUS = [ (p["title"] + " " + p["description"]) for p in PRODUCTS ]

VECT = TfidfVectorizer(stop_words="english")
TFIDF = VECT.fit_transform(CORPUS)  
def tfidf_reco(query=None, product_id=None, topk=5):
    if product_id:
        idx = next((i for i,p in enumerate(PRODUCTS) if p["id"]==product_id), None)
        if idx is None:
            return PRODUCTS[:topk]
        sims = linear_kernel(TFIDF[idx:idx+1], TFIDF).flatten()
    else:
        q_vec = VECT.transform([query])
        sims = linear_kernel(q_vec, TFIDF).flatten()
    ranked = np.argsort(-sims)
    picks = []
    for i in ranked:
        if product_id and PRODUCTS[i]["id"]==product_id:
            continue
        picks.append(PRODUCTS[i])
        if len(picks)>=topk:
            break
    return picks

@app.route("/recommend", methods=["POST"])
def recommend():
    body = request.get_json(force=True)
    query = body.get("query", None)
    product_id = body.get("product_id", None)
    results = tfidf_reco(query=query, product_id=product_id, topk=5)
    return jsonify({"version":"v2", "query": query, "product_id": product_id, "results": results})

@app.route("/health")
def health():
    return jsonify({"status":"ok","version":"v2"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
