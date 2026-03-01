<div align="center">

# 😊 SentiScope

### _Understand what people really feel — powered by AI_

[![Python](https://img.shields.io/badge/Python-3.10%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Flask](https://img.shields.io/badge/Flask-3.x-000000?style=for-the-badge&logo=flask&logoColor=white)](https://flask.palletsprojects.com)
[![Hugging Face](https://img.shields.io/badge/🤗%20HuggingFace-Transformers-FFD21E?style=for-the-badge)](https://huggingface.co)
[![MongoDB](https://img.shields.io/badge/MongoDB-7.x-47A248?style=for-the-badge&logo=mongodb&logoColor=white)](https://mongodb.com)
[![Tailwind CSS](https://img.shields.io/badge/Tailwind_CSS-CDN-06B6D4?style=for-the-badge&logo=tailwindcss&logoColor=white)](https://tailwindcss.com)

An AI-powered web app that analyzes the sentiment of social media posts, product reviews, and any free-form text — classifying them as **Positive** ✅, **Negative** ❌, or **Neutral** ➖ with confidence scores and beautiful visualized reports.

---

**[✨ Features](#-features)** · **[🛠️ Tech Stack](#️-tech-stack)** · **[🚀 Quick Start](#-quick-start)** · **[📡 API Reference](#-api-reference)** · **[📸 Screenshots](#-pages--routes)**

</div>

---

## ✨ Features

| | Feature | Description |
|---|---------|-------------|
| 🔍 | **Single Analysis** | Paste any text and get instant AI-powered sentiment classification |
| ⚡ | **Batch Analysis** | Analyze multiple reviews at once — one per line |
| 🎯 | **Three-Class Output** | Positive, Negative, or Neutral with confidence scores |
| 📊 | **Visual Dashboard** | Interactive charts — pie, bar, histogram & word cloud |
| 📜 | **History & CRUD** | Browse, search, and delete past analyses |
| 🌐 | **REST API** | Full JSON API for programmatic access |
| 💾 | **MongoDB Storage** | Every analysis persisted with timestamps & metadata |
| 📱 | **Responsive UI** | Clean Tailwind CSS design that works on all devices |

---

## 🛠️ Tech Stack

| Layer | Technology |
|-------|-----------|
| 🧠 **AI / NLP** | Hugging Face Transformers — DistilBERT (fine-tuned on SST-2) |
| 🐍 **Backend** | Flask 3.x with Flask-CORS |
| 🗄️ **Database** | MongoDB via PyMongo |
| 📈 **Visualization** | Matplotlib · Seaborn · WordCloud |
| 🎨 **Frontend** | Tailwind CSS (CDN) · Jinja2 Templates |

---

## 📁 Project Structure

```
📦 SentiScope
 ┣ 📜 app.py              → Flask application & routes
 ┣ 🧠 analyzer.py          → HuggingFace sentiment engine (singleton)
 ┣ 🗄️ database.py          → MongoDB data-access layer
 ┣ 📊 visualizer.py        → Chart generation (matplotlib/seaborn)
 ┣ ⚙️ config.py            → Configuration loader (.env)
 ┣ 📋 requirements.txt     → Python dependencies
 ┣ 🔒 .env                 → Environment variables (not committed)
 ┣ 🚫 .gitignore
 ┣ 📂 templates/
 ┃   ┣ base.html           → Shared layout (navbar · footer)
 ┃   ┣ index.html          → Home — analysis form
 ┃   ┣ result.html         → Single result with score breakdown
 ┃   ┣ batch.html          → Batch analysis page
 ┃   ┣ dashboard.html      → Visual dashboard with charts
 ┃   ┗ history.html        → Full analysis history table
 ┗ 📂 static/
     ┗ charts/             → Auto-generated chart images
```

---

## 📋 Prerequisites

Before you begin, make sure you have:

- ✅ **Python 3.10+** installed
- ✅ **MongoDB 6+** running locally (`mongodb://localhost:27017/`)
- ✅ **pip** package manager
- ✅ ~500 MB disk space (for the AI model download on first run)

---

## 🚀 Quick Start

### 1️⃣ Clone the repository

```bash
git clone https://github.com/ayushh9999/SentiScope.git
cd SentiScope
```

### 2️⃣ Create & activate a virtual environment

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# macOS / Linux
source venv/bin/activate
```

### 3️⃣ Install dependencies

```bash
pip install -r requirements.txt
```

### 4️⃣ Configure environment variables

Create or edit the `.env` file in the project root:

```env
# 🗄️ MongoDB
MONGO_URI=mongodb://localhost:27017/
MONGO_DB=sentiment_analyzer

# 🔐 Flask
FLASK_SECRET_KEY=your-super-secret-key
FLASK_DEBUG=True
FLASK_PORT=5000

# 🧠 AI Model
MODEL_NAME=distilbert-base-uncased-finetuned-sst-2-english
```

### 5️⃣ Start MongoDB

```bash
mongod
```

### 6️⃣ Run the app 🎉

```bash
python app.py
```

> 💡 **First run?** The DistilBERT model (~260 MB) will be auto-downloaded. Subsequent starts are instant.

Open your browser at **http://localhost:5000** and start analyzing!

---

## 📡 API Reference

All API endpoints return JSON. Perfect for integrating sentiment analysis into your own apps.

### 🔍 Analyze Single Text

```http
POST /api/analyze
Content-Type: application/json
```

**Request Body:**
```json
{
  "text": "I absolutely love this product!",
  "source": "api"
}
```

**Response** `200 OK`:
```json
{
  "id": "665f1a2b3c4d5e6f7a8b9c0d",
  "text": "I absolutely love this product!",
  "label": "POSITIVE",
  "score": 0.9987,
  "scores": {
    "positive": 0.9987,
    "negative": 0.0013,
    "neutral": 0.0
  }
}
```

---

### ⚡ Batch Analysis

```http
POST /api/analyze/batch
Content-Type: application/json
```

```json
{
  "texts": [
    "Great service!",
    "Worst experience ever.",
    "It was okay."
  ]
}
```

---

### 📊 Get Statistics

```http
GET /api/stats
```

Returns aggregated counts and average scores for each sentiment class.

---

### 📜 Get History

```http
GET /api/history?limit=50
```

Returns the most recent analyses (default limit: 100).

---

## 📸 Pages & Routes

| Route | Page | Description |
|-------|------|-------------|
| `/` | 🏠 **Home** | Enter text for instant sentiment analysis |
| `/batch` | ⚡ **Batch** | Analyze multiple texts at once |
| `/dashboard` | 📊 **Dashboard** | Visual reports with charts & word clouds |
| `/history` | 📜 **History** | Browse & manage all past analyses |

---

## 🧠 How It Works

```
📝 Input Text
    ↓
🧹 Text Cleaning (remove URLs, @mentions, normalize whitespace)
    ↓
🤖 DistilBERT Inference (HuggingFace Transformers pipeline)
    ↓
🎯 Neutral Detection (confidence < 60% → Neutral)
    ↓
💾 Store in MongoDB (with timestamp, source, scores)
    ↓
📊 Visualize on Dashboard (pie · bar · histogram · word cloud)
```

| Step | What Happens |
|------|-------------|
| 🧹 **Clean** | URLs, @mentions, and extra whitespace are stripped |
| 🤖 **Infer** | Text is passed through a DistilBERT model fine-tuned on SST-2 |
| 🎯 **Classify** | High-confidence → Positive/Negative · Low-confidence → Neutral |
| 💾 **Persist** | Results stored in MongoDB with timestamps & source metadata |
| 📊 **Visualize** | Dashboard aggregates data into beautiful charts |

---

## 🤝 Contributing

Contributions are welcome! Here's how:

1. 🍴 Fork the repository
2. 🌿 Create a feature branch (`git checkout -b feature/amazing-feature`)
3. 💾 Commit your changes (`git commit -m 'Add amazing feature'`)
4. 📤 Push to the branch (`git push origin feature/amazing-feature`)
5. 🔃 Open a Pull Request

---

## 📄 License

This project is licensed under the **MIT License** — see the [LICENSE](LICENSE) file for details.

---

<div align="center">

### ⭐ If you found this useful, give it a star!

Made with ❤️ using Python, Flask, HuggingFace & MongoDB

</div>
