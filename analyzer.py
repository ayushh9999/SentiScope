"""
Sentiment Analysis Engine
Uses Hugging Face Transformers (DistilBERT) to classify text sentiment.
"""

import re
from transformers import pipeline, AutoTokenizer, AutoModelForSequenceClassification
from config import Config


class SentimentAnalyzer:
    """Wraps a Hugging Face sentiment-analysis pipeline with neutral detection."""

    _instance = None

    def __new__(cls):
        """Singleton – load the model only once."""
        if cls._instance is None:
            cls._instance = super().__new__(cls)
            cls._instance._initialized = False
        return cls._instance

    def __init__(self):
        if self._initialized:
            return
        print(f"[SentimentAnalyzer] Loading model: {Config.MODEL_NAME} ...")
        self.tokenizer = AutoTokenizer.from_pretrained(Config.MODEL_NAME)
        self.model = AutoModelForSequenceClassification.from_pretrained(
            Config.MODEL_NAME
        )
        self.pipe = pipeline(
            "sentiment-analysis",
            model=self.model,
            tokenizer=self.tokenizer,
            truncation=True,
            max_length=512,
        )
        self._initialized = True
        print("[SentimentAnalyzer] Model loaded successfully.")

    # ------------------------------------------------------------------ #
    #  Public API                                                         #
    # ------------------------------------------------------------------ #
    def analyze(self, text: str) -> dict:
        """Analyse a single piece of text and return a sentiment dict.

        Returns
        -------
        dict  {"label": "POSITIVE" | "NEGATIVE" | "NEUTRAL",
               "score": float,                   # 0-1 confidence
               "scores": {"positive": …, "negative": …, "neutral": …}}
        """
        text = self._clean(text)
        if not text:
            return self._empty_result()

        result = self.pipe(text)[0]
        return self._interpret(result)

    def analyze_batch(self, texts: list[str]) -> list[dict]:
        """Analyse several texts at once (batched inference)."""
        cleaned = [self._clean(t) for t in texts]
        results = []
        for t in cleaned:
            if not t:
                results.append(self._empty_result())
            else:
                raw = self.pipe(t)[0]
                results.append(self._interpret(raw))
        return results

    # ------------------------------------------------------------------ #
    #  Internal helpers                                                   #
    # ------------------------------------------------------------------ #
    @staticmethod
    def _clean(text: str) -> str:
        """Basic text normalisation."""
        text = text.strip()
        text = re.sub(r"http\S+", "", text)          # remove URLs
        text = re.sub(r"@\w+", "", text)              # remove @mentions
        text = re.sub(r"#(\w+)", r"\1", text)         # keep hashtag text
        text = re.sub(r"\s+", " ", text).strip()
        return text

    @staticmethod
    def _interpret(raw: dict) -> dict:
        """Map the two-class output to a three-class result with a neutral
        zone for low-confidence predictions."""
        label = raw["label"].upper()   # POSITIVE / NEGATIVE
        score = raw["score"]

        # If the model is not very confident, mark as NEUTRAL
        if score < 0.60:
            final_label = "NEUTRAL"
            scores = {
                "positive": round(score if label == "POSITIVE" else 1 - score, 4),
                "negative": round(score if label == "NEGATIVE" else 1 - score, 4),
                "neutral": round(1 - score, 4),
            }
        else:
            final_label = label
            if label == "POSITIVE":
                scores = {
                    "positive": round(score, 4),
                    "negative": round(1 - score, 4),
                    "neutral": 0.0,
                }
            else:
                scores = {
                    "positive": round(1 - score, 4),
                    "negative": round(score, 4),
                    "neutral": 0.0,
                }

        return {"label": final_label, "score": round(score, 4), "scores": scores}

    @staticmethod
    def _empty_result() -> dict:
        return {
            "label": "NEUTRAL",
            "score": 0.0,
            "scores": {"positive": 0.0, "negative": 0.0, "neutral": 1.0},
        }
