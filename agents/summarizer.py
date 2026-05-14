from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.config import config
from utils.logger import get_logger

logger = get_logger(__name__)


class SummarizerAgent:
    def __init__(self):
        self.llm = ChatGroq(
            api_key=config.groq_api_key,
            model=config.groq_model,
            temperature=0.1
        )
    
    def summarize(self, report_text: str, analysis: str = None) -> str:
        logger.info("Generating summary")
        
        context = report_text[:1500]
        
        response = self.llm.invoke([
            SystemMessage(content="Summarize medical reports in 2-3 simple sentences."),
            HumanMessage(content=f"Summarize this:\n\n{context}")
        ])
        
        return response.content