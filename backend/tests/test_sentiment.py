from shared.sentiment_analyzer import analyze_sentiment

def test_positive():
    assert analyze_sentiment("I love this")["label"] == "positive"

def test_negative():
    assert analyze_sentiment("This is terrible")["label"] == "negative"

def test_neutral():
    assert analyze_sentiment("It is a table")["label"] == "neutral"
