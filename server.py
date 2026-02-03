from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from types import SimpleNamespace
from typing import List
import uuid

from engine.nodes import initialise, node1_question_generator, node3_answer_analysis
from clients.baml_adapter import adapter as b

app = FastAPI()


class ProjectModel(BaseModel):
    name: str
    description: List[str] = []
    tech_stack: List[str] = []
    complexity: int = 0


class StartRequest(BaseModel):
    projects: List[ProjectModel]


class AnswerRequest(BaseModel):
    question_id: str
    answer: str


# In-memory session store: interview_id -> state
_SESSIONS = {}


@app.post("/interview/start")
def start_interview(req: StartRequest):
    projects = []
    for p in req.projects:
        ns = SimpleNamespace()
        ns.name = p.name
        ns.description = p.description
        ns.tech_stack = p.tech_stack
        ns.complexity = p.complexity
        projects.append(ns)

    state = initialise(projects)

    # Generate first question
    state = node1_question_generator(state)

    iid = str(uuid.uuid4())
    _SESSIONS[iid] = state

    qid = state["active_question_id"]
    question = state["projects"][state["active_project_id"]]["question_ids"][qid]

    return {"interview_id": iid, "active_question": {"question_id": qid, "question": question}}


@app.post("/interview/{iid}/answer")
def submit_answer(iid: str, req: AnswerRequest):
    state = _SESSIONS.get(iid)
    if not state:
        raise HTTPException(status_code=404, detail="Interview not found")

    if req.question_id != state["active_question_id"]:
        raise HTTPException(status_code=400, detail="Question id mismatch")

    state["last_answer"] = req.answer
    state["turn_index"] += 1

    state = node3_answer_analysis(state)

    decision = state["decision"]
    intent = decision["intent"] if isinstance(decision, dict) else decision.intent

    if intent == "WrapUp":
        final = b.FinalAnalysis(state)
        return {"final": final, "decision": decision}

    # Generate next question
    state = node1_question_generator(state)
    qid = state["active_question_id"]
    question = state["projects"][state["active_project_id"]]["question_ids"][qid]

    return {"next_question": {"question_id": qid, "question": question}, "decision": decision}


@app.get("/interview/{iid}/state")
def get_state(iid: str):
    state = _SESSIONS.get(iid)
    if not state:
        raise HTTPException(status_code=404, detail="Interview not found")
    return state


@app.get("/interview/{iid}/final")
def get_final(iid: str):
    state = _SESSIONS.get(iid)
    if not state:
        raise HTTPException(status_code=404, detail="Interview not found")
    final = b.FinalAnalysis(state)
    return {"final": final}
