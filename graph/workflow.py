from datetime import datetime
from langgraph.graph import StateGraph, END
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from graph.state import MedicalReportState, AnalysisStatus
from graph.nodes import validate_node, analyze_node, summarize_node, answer_node
from utils.logger import get_logger
from monitoring.langsmith_config import metrics_collector

logger = get_logger(__name__)


def create_workflow():
    workflow = StateGraph(MedicalReportState)
    
    workflow.add_node("validate", validate_node)
    workflow.add_node("analyze", analyze_node)
    workflow.add_node("summarize", summarize_node)
    workflow.add_node("answer", answer_node)
    
    workflow.set_entry_point("validate")
    workflow.add_edge("validate", "analyze")
    workflow.add_edge("analyze", "summarize")
    
    workflow.add_conditional_edges(
        "summarize",
        lambda s: "answer" if s.get("question") else END,
        {"answer": "answer", END: END}
    )
    
    workflow.add_edge("answer", END)
    
    return workflow.compile()


def run_analysis(report_text: str) -> dict:
    logger.info("Starting analysis", length=len(report_text))
    start = datetime.now()
    
    app = create_workflow()
    
    initial_state = {
        "report_text": report_text,
        "status": AnalysisStatus.PENDING,
        "error": None,
        "validation_results": None,
        "analysis": None,
        "summary": None,
        "question": None,
        "answer": None,
        "chat_history": [],
        "retry_count": 0
    }
    
    try:
        result = app.invoke(initial_state)
        duration = (datetime.now() - start).total_seconds()
        metrics_collector.record("total_workflow", duration)
        logger.info("Analysis completed", duration=f"{duration:.2f}s")
        return result
    except Exception as e:
        logger.error("Workflow failed", error=str(e))
        return {"analysis": f"Error: {str(e)}", "summary": "Analysis failed", "status": AnalysisStatus.FAILED}


def answer_question(report_text: str, question: str, chat_history: list) -> str:
    logger.info("Answering question", question=question[:50])
    
    app = create_workflow()
    
    initial_state = {
        "report_text": report_text,
        "status": AnalysisStatus.PENDING,
        "error": None,
        "validation_results": None,
        "analysis": None,
        "summary": None,
        "question": question,
        "answer": None,
        "chat_history": chat_history or [],
        "retry_count": 0
    }
    
    try:
        result = app.invoke(initial_state)
        return result.get("answer", "Please consult your doctor.")
    except Exception as e:
        return f"Error: {str(e)}"