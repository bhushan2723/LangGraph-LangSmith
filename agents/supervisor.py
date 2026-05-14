import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.logger import get_logger
from graph.state import AnalysisStatus

logger = get_logger(__name__)


class SupervisorAgent:
    def decide_next(self, state: dict) -> AnalysisStatus:
        status = state.get("status", AnalysisStatus.PENDING)
        error = state.get("error")
        has_question = bool(state.get("question"))
        
        if error:
            return AnalysisStatus.FAILED
        
        if status == AnalysisStatus.PENDING:
            return AnalysisStatus.VALIDATING
        
        if status == AnalysisStatus.VALIDATING:
            validation = state.get("validation_results", {})
            if validation.get("is_valid", False):
                return AnalysisStatus.ANALYZING
            return AnalysisStatus.FAILED
        
        if status == AnalysisStatus.ANALYZING:
            return AnalysisStatus.SUMMARIZING
        
        if status == AnalysisStatus.SUMMARIZING:
            return AnalysisStatus.ANSWERING if has_question else AnalysisStatus.COMPLETED
        
        if status == AnalysisStatus.ANSWERING:
            return AnalysisStatus.COMPLETED
        
        return AnalysisStatus.COMPLETED
    
    def should_retry(self, state: dict) -> bool:
        retry_count = state.get("retry_count", 0)
        return retry_count < 2