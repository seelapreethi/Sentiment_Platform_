from shared.sentiment_analyzer import SentimentAnalyzer

def test_sentiment_empty_string():
    analyzer = SentimentAnalyzer(model_type="local")
    result = analyzer.analyze_sync("")
    assert result["sentiment_label"] in ["neutral", "positive", "negative"]

def test_sentiment_long_text():
    analyzer = SentimentAnalyzer(model_type="local")
    text = "This product is amazing. I love it. Highly recommended."
    result = analyzer.analyze_sync(text)
    assert "confidence_score" in result
