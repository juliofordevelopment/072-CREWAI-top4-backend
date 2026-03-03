from datetime import datetime, timezone
import fake_db


def create_analysis(analysis_data: dict):
    """Save a new analysis result to the in-memory database."""
    analysis = {
        "id": fake_db.next_id,
        "company": analysis_data["company"],
        "recommendation": analysis_data["recommendation"],
        "confidence_level": analysis_data["confidence_level"],
        "fundamental_score": analysis_data["fundamental_score"],
        "technical_score": analysis_data["technical_score"],
        "sentiment_score": analysis_data["sentiment_score"],
        "overall_score": analysis_data["overall_score"],
        "reasoning": analysis_data["reasoning"],
        "risk_factors": analysis_data["risk_factors"],
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    fake_db.analyses_db.append(analysis)
    fake_db.next_id += 1
    return analysis


def read_analyses():
    """Load all past analyses, most recent first."""
    return list(reversed(fake_db.analyses_db))


def read_analysis(id: int):
    """Load a single analysis by its ID."""
    for analysis in fake_db.analyses_db:
        if analysis["id"] == id:
            return analysis
    return None


def delete_analysis(id: int):
    """Delete an analysis by its ID."""
    for i, analysis in enumerate(fake_db.analyses_db):
        if analysis["id"] == id:
            fake_db.analyses_db.pop(i)
            return True
    return None
