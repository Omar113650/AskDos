from datetime import datetime
from typing import List, Dict

class EvaluationLogger:
    def __init__(self):
        self.logs: List[Dict] = []

    def log(self, question: str, answer: str, sources: List[dict]):
        self.logs.append({
            "timestamp": datetime.now().isoformat(),
            "question": question,
            "answer": answer[:200] + "..." if len(answer) > 200 else answer,
            "sources_count": len(sources),
            "has_sources": len(sources) > 0
        })

    def get_metrics(self):
        total = len(self.logs)
        with_sources = sum(1 for log in self.logs if log["has_sources"])
        accuracy_proxy = with_sources / total if total > 0 else 0
        
        return {
            "total_questions": total,
            "questions_with_sources": with_sources,
            "source_coverage": round(accuracy_proxy * 100, 1),
            "recent_logs": self.logs[-10:]  # آخر 10 للـ demo
        }

evaluation_logger = EvaluationLogger()