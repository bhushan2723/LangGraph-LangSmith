from langchain_groq import ChatGroq
from langchain_core.messages import SystemMessage, HumanMessage
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.config import config
from utils.logger import get_logger

logger = get_logger(__name__)


class QAAgent:
    def __init__(self):
        self.llm = ChatGroq(
            api_key=config.groq_api_key,
            model=config.groq_model,
            temperature=0.2
        )
    
    def answer(self, report_text: str, question: str, chat_history: list = None) -> str:
        logger.info("Answering question", question=question[:50])
        
        system_prompt = """You are a helpful medical AI assistant. Rules:
1. Answer ONLY based on the provided report
2. If not in report, say "I cannot find this in the report"
3. Keep answers brief (2-3 sentences)
4. Always end with: "Please consult your doctor." """
        
        user_prompt = f"""
Medical Report:
{report_text[:config.max_context_length]}

Question: {question}

Answer based ONLY on the report above.
"""
        
        response = self.llm.invoke([
            SystemMessage(content=system_prompt),
            HumanMessage(content=user_prompt)
        ])
        
        return response.content