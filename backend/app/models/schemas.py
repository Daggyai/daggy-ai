from pydantic import BaseModel
from typing import Optional, List

class AudioUploadResponse(BaseModel):
    audio_id: str
    status: str
    message: str

class AudioAnalysisResult(BaseModel):
    audio_id: str
    transcript: str
    detected_sounds: List[str]
    confidence: float

class DiagnosticRequest(BaseModel):
    audio_id: str
    symptoms: Optional[List[str]] = None
    patient_info: Optional[dict] = None

class DiagnosticResponse(BaseModel):
    diagnostic_id: str
    potential_conditions: List[dict]
    confidence_scores: List[float]
    recommendations: List[str]
    explanation: str

class ChatMessage(BaseModel):
    role: str  # "user" or "assistant"
    content: str

class ChatRequest(BaseModel):
    diagnostic_id: str
    messages: List[ChatMessage]
    question: str

class ChatResponse(BaseModel):
    response: str
    follow_up_suggestions: List[str]