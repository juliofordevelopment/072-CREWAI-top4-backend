from pydantic import BaseModel
from typing import List
from datetime import datetime


# What the user sends us (just the company name)
class AnalysisRequest(BaseModel):
    company: str


# What we send back (the full analysis result)
class AnalysisResponse(BaseModel):
    id: int
    company: str
    recommendation: str
    confidence_level: str
    fundamental_score: int
    technical_score: int
    sentiment_score: int
    overall_score: int
    reasoning: List[str]
    risk_factors: List[str]
    created_at: datetime
