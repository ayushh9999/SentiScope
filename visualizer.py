"""
Visualization Module
Generates matplotlib/seaborn charts and saves them as PNGs for the dashboard.
"""

import os
import uuid
import matplotlib
matplotlib.use("Agg")  # non-interactive backend

import matplotlib.pyplot as plt
import seaborn as sns
from wordcloud import WordCloud
from config import Config


# Ensure chart directory exists
os.makedirs(Config.CHART_DIR, exist_ok=True)

# Colour palette
COLORS = {"POSITIVE": "#28a745", "NEGATIVE": "#dc3545", "NEUTRAL": "#ffc107"}
SNS_PALETTE = [COLORS["POSITIVE"], COLORS["NEGATIVE"], COLORS["NEUTRAL"]]


def _save(fig, prefix: str) -> str:
    """Save figure and return the filename (relative to static/)."""
    fname = f"{prefix}_{uuid.uuid4().hex[:8]}.png"
    path = os.path.join(Config.CHART_DIR, fname)
    fig.savefig(path, bbox_inches="tight", dpi=120, transparent=False)
    plt.close(fig)
    return f"charts/{fname}"


def pie_chart(stats: dict) -> str:
    """Sentiment distribution pie chart. Returns relative static path."""
    labels, sizes, colors = [], [], []
    for key in ("positive", "negative", "neutral"):
        count = stats.get(key, 0)
        if count > 0:
            labels.append(key.capitalize())
            sizes.append(count)
            colors.append(COLORS[key.upper()])

    if not sizes:
        return None

    fig, ax = plt.subplots(figsize=(5, 5))
    wedges, texts, autotexts = ax.pie(
        sizes,
        labels=labels,
        colors=colors,
        autopct="%1.1f%%",
        startangle=140,
        textprops={"fontsize": 12},
    )
    for t in autotexts:
        t.set_fontweight("bold")
    ax.set_title("Sentiment Distribution", fontsize=14, fontweight="bold", pad=15)
    return _save(fig, "pie")


def bar_chart(stats: dict) -> str:
    """Sentiment counts bar chart."""
    labels = ["Positive", "Negative", "Neutral"]
    counts = [stats.get("positive", 0), stats.get("negative", 0), stats.get("neutral", 0)]

    fig, ax = plt.subplots(figsize=(6, 4))
    bars = ax.bar(labels, counts, color=SNS_PALETTE, edgecolor="white", linewidth=1.2)
    for bar, count in zip(bars, counts):
        ax.text(
            bar.get_x() + bar.get_width() / 2,
            bar.get_height() + 0.3,
            str(count),
            ha="center",
            fontweight="bold",
            fontsize=12,
        )
    ax.set_ylabel("Count", fontsize=12)
    ax.set_title("Sentiment Counts", fontsize=14, fontweight="bold")
    sns.despine()
    return _save(fig, "bar")


def score_histogram(analyses: list[dict]) -> str:
    """Histogram of confidence scores coloured by sentiment."""
    if not analyses:
        return None

    fig, ax = plt.subplots(figsize=(7, 4))
    for label, colour in COLORS.items():
        scores = [a["score"] for a in analyses if a.get("label") == label]
        if scores:
            ax.hist(scores, bins=15, alpha=0.65, label=label.capitalize(), color=colour)
    ax.set_xlabel("Confidence Score", fontsize=12)
    ax.set_ylabel("Frequency", fontsize=12)
    ax.set_title("Score Distribution", fontsize=14, fontweight="bold")
    ax.legend()
    sns.despine()
    return _save(fig, "hist")


def word_cloud(analyses: list[dict], sentiment: str = None) -> str:
    """Generate a word cloud from analysis texts, optionally filtered by sentiment."""
    if sentiment:
        texts = [a["text"] for a in analyses if a.get("label") == sentiment.upper()]
    else:
        texts = [a["text"] for a in analyses]

    combined = " ".join(texts)
    if not combined.strip():
        return None

    wc = WordCloud(
        width=800,
        height=400,
        background_color="white",
        colormap="viridis",
        max_words=100,
    ).generate(combined)

    fig, ax = plt.subplots(figsize=(10, 5))
    ax.imshow(wc, interpolation="bilinear")
    ax.axis("off")
    title = f"Word Cloud – {sentiment.capitalize()}" if sentiment else "Word Cloud – All"
    ax.set_title(title, fontsize=14, fontweight="bold", pad=10)
    return _save(fig, "wc")


def generate_all_charts(stats: dict, analyses: list[dict]) -> dict:
    """Convenience: build every chart and return a dict of paths."""
    charts = {}
    p = pie_chart(stats)
    if p:
        charts["pie"] = p
    b = bar_chart(stats)
    if b:
        charts["bar"] = b
    h = score_histogram(analyses)
    if h:
        charts["histogram"] = h
    w = word_cloud(analyses)
    if w:
        charts["wordcloud"] = w
    return charts
