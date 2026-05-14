from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.config import config
from utils.logger import get_logger

logger = get_logger(__name__)


class ValidatorAgent:
    def __init__(self):
        self.llm = ChatGroq(
            api_key=config.groq_api_key,
            model=config.groq_model,
            temperature=0.0
        )
    
    def validate(self, report_text: str) -> dict:
        logger.info("Validating report", length=len(report_text))
        
        errors = []
        warnings = []
        
        if not report_text or len(report_text.strip()) < 50:
            errors.append("Report text is too short")
        
        medical_keywords = ["patient", "blood", "result", "test", "hb", "wbc", "sugar"]
        has_medical = any(k in report_text.lower() for k in medical_keywords)
        
        if not has_medical:
            warnings.append("No medical terms detected")
        
        return {
            "is_valid": len(errors) == 0,
            "errors": errors,
            "warnings": warnings,
            "metadata": {"length": len(report_text), "has_medical_terms": has_medical}
        }