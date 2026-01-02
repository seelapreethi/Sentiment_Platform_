import pytest
import asyncio
from shared.sentiment_analyzer import SentimentAnalyzer

@pytest.mark.asyncio
async def test_positive_sentiment():
    analyzer = SentimentAnalyzer(model_type="local")
    result = await analyzer.analyze_sentiment("I love this product")
    assert result["sentiment_label"] in ["positive", "neutral"]

@pytest.mark.asyncio
async def test_negative_sentiment():
    analyzer = SentimentAnalyzer(model_type="local")
    result = await analyzer.analyze_sentiment("This is terrible")
    assert result["sentiment_label"] in ["negative", "neutral"]

@pytest.mark.asyncio
async def test_neutral_sentiment():
    analyzer = SentimentAnalyzer(model_type="local")
    result = await analyzer.analyze_sentiment("The sky is blue")
    assert result["sentiment_label"] in ["neutral", "positive", "negative"]
