from pydantic import BaseModel
from typing import Optional, List, Any
from datetime import datetime

class LoginRequest(BaseModel):
    username: str
    password: str

class TokenResponse(BaseModel):
    access_token: str
    token_type: str = "bearer"
    role: str
    username: str


class ChatRequest(BaseModel):
    question: str
    history: Optional[List[dict]] = None


class SearchSuggestion(BaseModel):
    value: str
    label: str
    category: str


class DashboardSummary(BaseModel):
    total_cases: int
    pending: int
    convicted: int
    acquitted: int
    avg_resolution_days: int
    recent_activity: List[dict]
    ai_summary: str


class AnalyticsResponse(BaseModel):
    overview: dict
    trends: List[dict]
    crime_distribution: List[dict]
    ipc_frequency: List[dict]
    verdict_distribution: List[dict]
    jurisdiction_stats: List[dict]
    backlog_heatmap: List[dict]

class CaseSchema(BaseModel):
    case_id: str
    title: str
    year: int
    jurisdiction: str
    crime_type: str
    ipc_sections: List[str]
    summary: str
    full_judgment: Optional[str] = None
    parties: Optional[Any] = None
    evidence: Optional[str] = None
    verdict: str
    sentence: Optional[str] = None
    similarity_score: Optional[float] = None

    class Config:
        from_attributes = True

class IPCSectionResult(BaseModel):
    section: str
    title: str
    confidence: float
    reasoning: str
    evidence_snippet: str

class PDFAnalysisResult(BaseModel):
    case_summary: str
    crime_classification: str
    severity: str
    named_entities: dict
    ipc_sections: List[IPCSectionResult]
    full_text_preview: str

class AIInsightRequest(BaseModel):
    case_id: Optional[str] = None
    text: Optional[str] = None

class AIInsightResponse(BaseModel):
    summary: str
    recommended_ipc: List[IPCSectionResult]
    aggravating_factors: List[str]
    mitigating_factors: List[str]
    sentencing_advisory: str
    reasoning: str
