from typing import TypedDict, List, Dict, Any, Optional
from enum import Enum
from datetime import datetime


class AnalysisStatus(str, Enum):
    PENDING = "pending"
    VALIDATING = "validating"
    ANALYZING = "analyzing"
    SUMMARIZING = "summarizing"
    ANSWERING = "answering"
    COMPLETED = "completed"
    FAILED = "failed"


class MedicalReportState(TypedDict):
    report_text: str
    status: AnalysisStatus
    error: Optional[str]
    validation_results: Optional[Dict]
    analysis: Optional[str]
    summary: Optional[str]
    question: Optional[str]
    answer: Optional[str]
    chat_history: List[Dict[str, str]]
    retry_count: int