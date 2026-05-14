import time
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from agents.validator import ValidatorAgent
from agents.analyzer import AnalyzerAgent
from agents.summarizer import SummarizerAgent
from agents.qa_agent import QAAgent
from graph.state import AnalysisStatus
from utils.logger import get_logger
from monitoring.langsmith_config import metrics_collector

logger = get_logger(__name__)

validator = ValidatorAgent()
analyzer = AnalyzerAgent()
summarizer = SummarizerAgent()
qa_agent = QAAgent()


def validate_node(state: dict) -> dict:
    logger.info("Validation node")
    start = time.time()
    
    try:
        result = validator.validate(state.get("report_text", ""))
        metrics_collector.record("validation", time.time() - start)
        return {"validation_results": result, "status": AnalysisStatus.VALIDATING}
    except Exception as e:
        return {"error": str(e), "status": AnalysisStatus.FAILED}


def analyze_node(state: dict) -> dict:
    logger.info("Analysis node")
    start = time.time()
    
    try:
        result = analyzer.analyze(state.get("report_text", ""))
        metrics_collector.record("analysis", time.time() - start)
        return {
            "analysis": result.get("analysis"),
            "key_findings": result.get("key_findings", []),
            "areas_of_concern": result.get("areas_of_concern", []),
            "recommendations": result.get("recommendations", []),
            "status": AnalysisStatus.ANALYZING
        }
    except Exception as e:
        return {"error": str(e), "status": AnalysisStatus.FAILED}


def summarize_node(state: dict) -> dict:
    logger.info("Summarization node")
    start = time.time()
    
    try:
        summary = summarizer.summarize(state.get("report_text", ""), state.get("analysis"))
        metrics_collector.record("summarization", time.time() - start)
        return {"summary": summary, "status": AnalysisStatus.SUMMARIZING}
    except Exception as e:
        return {"summary": "Summary generation failed", "status": AnalysisStatus.SUMMARIZING}


def answer_node(state: dict) -> dict:
    logger.info("Answer node")
    start = time.time()
    
    try:
        answer = qa_agent.answer(
            state.get("report_text", ""),
            state.get("question", ""),
            state.get("chat_history", [])
        )
        metrics_collector.record("qa", time.time() - start)
        
        chat_history = state.get("chat_history", [])
        chat_history.append({"question": state.get("question", ""), "answer": answer})
        
        return {"answer": answer, "chat_history": chat_history, "status": AnalysisStatus.ANSWERING}
    except Exception as e:
        return {"answer": "Sorry, couldn't answer that.", "status": AnalysisStatus.FAILED}