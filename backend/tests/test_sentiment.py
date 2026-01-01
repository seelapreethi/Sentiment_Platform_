from shared.sentiment_analyzer import SentimentAnalyzer

analyzer = SentimentAnalyzer()

def test_positive_sentiment():
    result = analyzer.analyze("I love this product")
    assert result["sentiment"] == "positive"

def test_negative_sentiment():
    result = analyzer.analyze("This is terrible")
    assert result["sentiment"] == "negative"

def test_neutral_sentiment():
    result = analyzer.analyze("The sky is blue")
    assert result["sentiment"] == "neutral"
