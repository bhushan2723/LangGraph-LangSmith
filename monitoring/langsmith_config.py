import os
from datetime import datetime
import sys
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from utils.config import config
from utils.logger import get_logger

logger = get_logger(__name__)

# LangSmith setup
if config.langsmith_tracing and config.langsmith_api_key:
    os.environ["LANGSMITH_API_KEY"] = config.langsmith_api_key
    os.environ["LANGSMITH_PROJECT"] = config.langsmith_project
    os.environ["LANGSMITH_TRACING"] = "true"
    logger.info(f"LangSmith enabled: {config.langsmith_project}")
else:
    logger.info("LangSmith disabled")


class MetricsCollector:
    def __init__(self):
        self.metrics = {}
    
    def record(self, name: str, value: float, tags: dict = None):
        self.metrics[f"{name}_{datetime.now()}"] = {
            "value": value,
            "tags": tags or {},
            "timestamp": datetime.now().isoformat()
        }
        logger.info(f"Metric: {name}={value:.2f}s")
    
    def get_metrics(self):
        return self.metrics


metrics_collector = MetricsCollector()