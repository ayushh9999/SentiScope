"""
AI-Based Sentiment Analyzer – Flask Application
"""

import os
from flask import Flask, render_template, request, jsonify, redirect, url_for, flash
from flask_cors import CORS
from config import Config
from analyzer import SentimentAnalyzer
from database import Database
from visualizer import generate_all_charts

# ------------------------------------------------------------------ #
#  App factory                                                        #
# ------------------------------------------------------------------ #
app = Flask(__name__)
app.secret_key = Config.SECRET_KEY
CORS(app)

# Ensure static/charts exists
os.makedirs(Config.CHART_DIR, exist_ok=True)

# Eagerly load the model so the first request isn't slow
analyzer = SentimentAnalyzer()

# Connect to Mongo (non-blocking – pages still work if Mongo is down)
Database.connect()


# ================================================================== #
#  WEB ROUTES (HTML pages)                                            #
# ================================================================== #
@app.route("/")
def index():
    """Landing page with the analysis form."""
    recent = Database.get_all_analyses(limit=10)
    return render_template("index.html", recent=recent)


@app.route("/analyze", methods=["POST"])
def analyze():
    """Handle form submission – analyse text and redirect."""
    text = request.form.get("text", "").strip()
    source = request.form.get("source", "manual")

    if not text:
        flash("Please enter some text to analyse.", "warning")
        return redirect(url_for("index"))

    result = analyzer.analyze(text)
    doc_id = Database.save_analysis(text, result, source)

    return render_template(
        "result.html", text=text, result=result, doc_id=doc_id
    )


@app.route("/batch", methods=["GET", "POST"])
def batch():
    """Batch analysis – paste multiple reviews (one per line)."""
    if request.method == "GET":
        return render_template("batch.html", results=None)

    raw = request.form.get("texts", "")
    source = request.form.get("source", "batch")
    lines = [l.strip() for l in raw.splitlines() if l.strip()]

    if not lines:
        flash("Please enter at least one line of text.", "warning")
        return redirect(url_for("batch"))

    results = analyzer.analyze_batch(lines)
    items = [{"text": t, "result": r, "source": source} for t, r in zip(lines, results)]
    Database.save_batch(items)

    return render_template("batch.html", results=items)


@app.route("/dashboard")
def dashboard():
    """Visual dashboard with charts and stats."""
    stats = Database.get_sentiment_stats()
    analyses = Database.get_all_analyses(limit=500)
    charts = generate_all_charts(stats, analyses) if analyses else {}
    return render_template("dashboard.html", stats=stats, charts=charts)


@app.route("/history")
def history():
    """Full analysis history."""
    analyses = Database.get_all_analyses(limit=200)
    return render_template("history.html", analyses=analyses)


@app.route("/delete/<analysis_id>", methods=["POST"])
def delete(analysis_id):
    Database.delete_analysis(analysis_id)
    flash("Analysis deleted.", "info")
    return redirect(url_for("history"))


# ================================================================== #
#  REST API  (JSON)                                                   #
# ================================================================== #
@app.route("/api/analyze", methods=["POST"])
def api_analyze():
    """POST { "text": "…", "source": "api" } → sentiment result."""
    data = request.get_json(force=True)
    text = data.get("text", "").strip()
    if not text:
        return jsonify({"error": "Missing 'text' field"}), 400

    result = analyzer.analyze(text)
    doc_id = Database.save_analysis(text, result, data.get("source", "api"))
    return jsonify({"id": doc_id, "text": text, **result})


@app.route("/api/analyze/batch", methods=["POST"])
def api_analyze_batch():
    """POST { "texts": ["…", "…"] } → list of results."""
    data = request.get_json(force=True)
    texts = data.get("texts", [])
    if not texts:
        return jsonify({"error": "Missing 'texts' array"}), 400

    results = analyzer.analyze_batch(texts)
    items = [{"text": t, "result": r, "source": "api"} for t, r in zip(texts, results)]
    Database.save_batch(items)
    return jsonify({"count": len(items), "results": items})


@app.route("/api/stats")
def api_stats():
    stats = Database.get_sentiment_stats()
    return jsonify(stats)


@app.route("/api/history")
def api_history():
    limit = request.args.get("limit", 100, type=int)
    analyses = Database.get_all_analyses(limit=limit)
    return jsonify(analyses)


# ================================================================== #
#  Run                                                                 #
# ================================================================== #
if __name__ == "__main__":
    app.run(host="0.0.0.0", port=Config.PORT, debug=Config.DEBUG)
