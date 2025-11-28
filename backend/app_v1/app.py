from flask import Flask, request, jsonify
import json
import os

app = Flask(__name__)
DATA_FILE = os.path.join(os.path.dirname(__file__), "sample_products.json")

with open(DATA_FILE, "r", encoding="utf-8") as f:
    PRODUCTS = json.load(f)

def keyword_reco(query, topk=5):
    q = query.lower()
    scored = []
    for p in PRODUCTS:
        score = 0
        text = (p.get("title","") + " " + p.get("description","")).lower()
        for tok in q.split():
            if tok in text:
                score += 1
        scored.append((score, p))
    scored = sorted(scored, key=lambda x: x[0], reverse=True)
    return [p for s,p in scored if s>0][:topk] or PRODUCTS[:topk]

@app.route("/recommend", methods=["POST"])
def recommend():
    body = request.get_json(force=True)
    query = body.get("query", "") or body.get("product_id", "")
    results = keyword_reco(query, topk=5)
    return jsonify({"version":"v1", "query": query, "results": results})

@app.route("/health")
def health():
    return jsonify({"status":"ok","version":"v1"})

if __name__ == "__main__":
    app.run(host="0.0.0.0", port=5000)
