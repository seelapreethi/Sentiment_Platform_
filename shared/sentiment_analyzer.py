import asyncio
import json
import os
from typing import Any

import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

try:
    from transformers import pipeline
except Exception:  # optional at runtime
    pipeline = None

SENTIMENT_LABEL_MAP = {
    "POSITIVE": "positive",
    "NEGATIVE": "negative",
}


class SentimentAnalyzer:
    def __init__(self, model_type: str = "local", model_name: str | None = None):
        self.model_type = model_type
        self.sentiment_model_name = model_name or "distilbert-base-uncased-finetuned-sst-2-english"
        self.sentiment_pipeline = None

        if model_type == "external":
            self.api_key = os.getenv("GROQ_API_KEY")
            if not self.api_key:
                raise RuntimeError("GROQ_API_KEY not set")

            self.client = httpx.AsyncClient(
                base_url="https://api.groq.com/openai/v1",
                headers={"Authorization": f"Bearer {self.api_key}"},
                timeout=30,
            )
        elif model_type != "local":
            raise ValueError("Invalid model_type")

    def _load_pipeline(self):
        if self.sentiment_pipeline is not None:
            return
        if pipeline is None:
            return
        self.sentiment_pipeline = pipeline(
            "text-classification",
            model=self.sentiment_model_name,
            device=-1,
        )

    @staticmethod
    def _lexicon_fallback(text: str) -> dict[str, Any]:
        sample = text.lower()
        positive_tokens = ["love", "great", "amazing", "good", "excellent", "awesome"]
        negative_tokens = ["hate", "bad", "terrible", "awful", "worst", "disappointed"]

        pos = sum(token in sample for token in positive_tokens)
        neg = sum(token in sample for token in negative_tokens)

        if pos > neg:
            return {"sentiment_label": "positive", "confidence_score": 0.65, "model_name": "lexicon-fallback"}
        if neg > pos:
            return {"sentiment_label": "negative", "confidence_score": 0.65, "model_name": "lexicon-fallback"}
        return {"sentiment_label": "neutral", "confidence_score": 0.5, "model_name": "lexicon-fallback"}

    async def analyze_sentiment(self, text: str) -> dict:
        if not text:
            return {
                "sentiment_label": "neutral",
                "confidence_score": 0.0,
                "model_name": "none",
            }

        text = text[:512]

        if self.model_type == "local":
            try:
                self._load_pipeline()
                if self.sentiment_pipeline is None:
                    return self._lexicon_fallback(text)

                result = self.sentiment_pipeline(text)[0]
                label = SENTIMENT_LABEL_MAP.get(result["label"], "neutral")

                return {
                    "sentiment_label": label,
                    "confidence_score": float(result["score"]),
                    "model_name": self.sentiment_model_name,
                }
            except Exception:
                return self._lexicon_fallback(text)

        return await self._external_sentiment(text)

    def analyze_sync(self, text: str) -> dict:
        return asyncio.run(self.analyze_sentiment(text))

    @retry(stop=stop_after_attempt(3), wait=wait_exponential())
    async def _external_sentiment(self, text: str) -> dict:
        payload = {
            "model": "llama3-8b-8192",
            "messages": [
                {"role": "system", "content": "Return JSON only."},
                {
                    "role": "user",
                    "content": (
                        "Classify sentiment and return JSON with keys "
                        "sentiment_label (positive|negative|neutral) and confidence_score (0..1). "
                        f"Text: {text}"
                    ),
                },
            ],
        }

        res = await self.client.post("/chat/completions", json=payload)
        content = res.json()["choices"][0]["message"]["content"]
        parsed = json.loads(content)

        return {
            "sentiment_label": parsed["sentiment_label"],
            "confidence_score": float(parsed["confidence_score"]),
            "model_name": "groq-llama3",
        }


sentiment_analyzer = SentimentAnalyzer(model_type="local")
