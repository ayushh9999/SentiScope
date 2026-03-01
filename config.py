import os
from dotenv import load_dotenv

load_dotenv()


class Config:
    """Application configuration loaded from environment variables."""

    # Flask
    SECRET_KEY = os.getenv("FLASK_SECRET_KEY", "dev-secret-key")
    DEBUG = os.getenv("FLASK_DEBUG", "False").lower() in ("true", "1")
    PORT = int(os.getenv("FLASK_PORT", 5000))

    # MongoDB
    MONGO_URI = os.getenv("MONGO_URI", "mongodb://localhost:27017/")
    MONGO_DB = os.getenv("MONGO_DB", "sentiment_analyzer")

    # Hugging Face Model
    MODEL_NAME = os.getenv(
        "MODEL_NAME", "distilbert-base-uncased-finetuned-sst-2-english"
    )

    # Chart output directory
    CHART_DIR = os.path.join(
        os.path.dirname(os.path.abspath(__file__)), "static", "charts"
    )
