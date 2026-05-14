from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.config import config
from utils.logger import get_logger

logger = get_logger(__name__)


class AnalyzerAgent:
    def __init__(self):
        self.llm = ChatGroq(
            api_key=config.groq_api_key,
            model=config.groq_model,
            temperature=config.temperature
        )
    
    def analyze(self, report_text: str) -> dict:
        logger.info("Starting analysis")
        
        system_prompt = """You are a medical AI assistant. Analyze the report and provide:

**Key Findings** - List 3-5 important observations
**Areas of Concern** - List any abnormal values
**Recommendations** - List 2-3 suggested next steps

Always remind to consult a doctor. Use simple language."""
        
        user_prompt = f"Analyze this medical report:\n\n{report_text[:config.max_context_length]}"
        
        response = self.llm.invoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ])
        
        logger.info("Analysis completed")
        
        return {
            "analysis": response.content,
            "key_findings": self._extract_bullets(response.content),
            "areas_of_concern": self._extract_section(response.content, "Areas of Concern"),
            "recommendations": self._extract_section(response.content, "Recommendations")
        }
    
    def _extract_bullets(self, text: str) -> list:
        bullets = []
        for line in text.split('\n'):
            line = line.strip()
            if line and line.startswith(('-', '•', '*')):
                bullets.append(line[1:].strip())
        return bullets[:5]
    
    def _extract_section(self, text: str, section: str) -> list:
        bullets = []
        found = False
        for line in text.split('\n'):
            if section.lower() in line.lower():
                found = True
                continue
            if found and line.strip().startswith(('-', '•', '*')):
                bullets.append(line.strip('•*- \n'))
            elif found and not line.strip():
                break
        return bullets[:3] if bullets else ["Consult your doctor"]