import os
import asyncio
from transformers import pipeline
import httpx
from tenacity import retry, stop_after_attempt, wait_exponential

SENTIMENT_LABEL_MAP = {
    "POSITIVE": "positive",
    "NEGATIVE": "negative"
}

EMOTION_ALLOWED = {"joy", "sadness", "anger", "fear", "surprise", "neutral"}


class SentimentAnalyzer:
    def __init__(self, model_type: str = "local", model_name: str = None):
        self.model_type = model_type

        if model_type == "local":
            self.sentiment_model_name = (
                model_name or "distilbert-base-uncased-finetuned-sst-2-english"
            )

            self.sentiment_pipeline = pipeline(
                "text-classification",
                model=self.sentiment_model_name,
                device=-1
            )

        elif model_type == "external":
            self.api_key = os.getenv("GROQ_API_KEY")
            if not self.api_key:
                raise RuntimeError("GROQ_API_KEY not set")

            self.client = httpx.AsyncClient(
                base_url="https://api.groq.com/openai/v1",
                headers={"Authorization": f"Bearer {self.api_key}"},
                timeout=30
            )
        else:
            raise ValueError("Invalid model_type")

    async def analyze_sentiment(self, text: str) -> dict:
        if not text:
            return {
                "sentiment_label": "neutral",
                "confidence_score": 0.0,
                "model_name": "none"
            }

        text = text[:512]

        if self.model_type == "local":
            result = self.sentiment_pipeline(text)[0]
            label = SENTIMENT_LABEL_MAP.get(result["label"], "neutral")

            return {
                "sentiment_label": label,
                "confidence_score": float(result["score"]),
                "model_name": self.sentiment_model_name
            }

        return await self._external_sentiment(text)

    @retry(stop=stop_after_attempt(3), wait=wait_exponential())
    async def _external_sentiment(self, text: str) -> dict:
        payload = {
            "model": "llama3-8b-8192",
            "messages": [
                {"role": "system", "content": "Return JSON only."},
                {"role": "user", "content": f"Classify sentiment: {text}"}
            ]
        }

        res = await self.client.post("/chat/completions", json=payload)
        parsed = eval(res.json()["choices"][0]["message"]["content"])

        return {
            "sentiment_label": parsed["sentiment_label"],
            "confidence_score": float(parsed["confidence_score"]),
            "model_name": "groq-llama3"
        }


# ✅ SINGLE SHARED INSTANCE (IMPORTANT)
sentiment_analyzer = SentimentAnalyzer(model_type="local")
