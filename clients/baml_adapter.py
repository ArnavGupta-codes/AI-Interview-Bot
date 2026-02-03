from typing import Any, Dict

try:
    from baml_client import b
except Exception:
    b = None


class BamlAdapter:
    @staticmethod
    def GenerateQuestion(state: Dict[str, Any], intent: str, urgency: float):
        if b is None:
            # mock response
            return type("Q", (), {"question_id": "q_mock", "question": "(MOCK) Explain a hash table.", "parent_question_id": None})()
        return b.GenerateQuestion(state=state, intent=intent, urgency=urgency)

    @staticmethod
    def AnalyzeAnswer(question: str, answer: str, state: Dict[str, Any]):
        if b is None:
            # mock analysis
            analysis = type("A", (), {"analysis": {"clarity": 3, "correctness": 3, "depth": 2, "review": "Short mock review", "uncovered_gaps": []}, "pastContext": type("P", (), {"weak_areas": [], "strong_areas": [], "unanswered_concepts": [], "coverage_score": 0.4}), "decision": {"intent": "MoveOn", "urgency": 0.1, "confidence": 0.5, "rationale": "Mock"}})()
            return analysis
        return b.AnalyzeAnswer(question=question, answer=answer, state=state)

    @staticmethod
    def ExtractProjects(markdown: str):
        if b is None:
            return []
        return b.ExtractProjects(markdown)

    @staticmethod
    def FinalAnalysis(state: Dict[str, Any]):
        if b is None:
            return "(MOCK) Final analysis not available because baml client is not installed."
        return b.FinalAnalysis(state)


# convenience export
adapter = BamlAdapter()
