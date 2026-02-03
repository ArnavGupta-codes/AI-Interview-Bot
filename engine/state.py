from typing import List, Dict, Optional, Literal, Any
from pydantic import BaseModel, Field


class AnswerAnalysis(BaseModel):
    clarity: int = 0
    correctness: int = 0
    depth: int = 0
    review: str = ""
    uncovered_gaps: List[str] = Field(default_factory=list)


class ProjectPastContext(BaseModel):
    weak_areas: List[str] = Field(default_factory=list)
    strong_areas: List[str] = Field(default_factory=list)
    unanswered_concepts: List[str] = Field(default_factory=list)
    coverage_score: float = 0.0


class ProjectState(BaseModel):
    name: str
    description: List[str] = Field(default_factory=list)
    claimed_stack: List[str] = Field(default_factory=list)
    complexity: int = 0

    question_ids: Dict[str, str] = Field(default_factory=dict)
    followup_count: Dict[str, int] = Field(default_factory=dict)
    parent_questions: Dict[str, str] = Field(default_factory=dict)
    per_question_answer_analysis: Dict[str, AnswerAnalysis] = Field(default_factory=dict)

    overall_analysis: ProjectPastContext = Field(default_factory=ProjectPastContext)


class InterviewDecision(BaseModel):
    intent: Literal[
        "ProbeDepth",
        "Clarify",
        "Challenge",
        "MoveOn",
        "SwitchProject",
        "WrapUp",
    ]
    urgency: float = 0.0
    confidence: float = 0.0
    rationale: str = ""


class InterviewState(BaseModel):
    stage: Literal["Intro", "DeepDive", "FollowUp", "WrapUp"] = "Intro"
    turn_index: int = 0
    max_turns: int = 20

    max_followups_per_question: int = 3
    max_questions_per_project: int = 6

    projects_done: Dict[str, bool] = Field(default_factory=dict)

    active_project_id: Optional[str] = None
    active_question_id: Optional[str] = None

    projects: Dict[str, ProjectState] = Field(default_factory=dict)
    decision: InterviewDecision = Field(default_factory=lambda: InterviewDecision(intent="ProbeDepth", urgency=0.3, confidence=0.6, rationale="Initial probing"))
    last_answer: Optional[str] = None

    def to_dict(self) -> Dict[str, Any]:
        return self.dict()
