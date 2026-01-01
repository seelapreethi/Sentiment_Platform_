from shared.models import SocialMediaPost, SentimentAnalysis
from datetime import datetime

async def save_post_and_analysis(db, post, sentiment, emotion):
    try:
        post["created_at"] = datetime.fromisoformat(
            post["created_at"].replace("Z", "")
        )
        db_post = SocialMediaPost(**post)
        db.add(db_post)
        await db.flush()

        analysis = SentimentAnalysis(
            post_id=db_post.post_id,
            model_name=sentiment.get("model_name", "local-model"),  # ✅ FIX
            sentiment_label=sentiment["sentiment_label"],
            confidence_score=sentiment["confidence_score"],
            emotion=emotion.get("emotion", "neutral")
        )

        db.add(analysis)
        await db.commit()

        return db_post.id, analysis.id
    except:
        await db.rollback()
        raise
