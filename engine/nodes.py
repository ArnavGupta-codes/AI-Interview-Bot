from typing import Dict, Any
from .state import InterviewState
from clients.baml_adapter import adapter as b


def node1_question_generator(state: Dict[str, Any]) -> Dict[str, Any]:
    project = state["projects"][state["active_project_id"]]
    decision = state["decision"]

    question = b.GenerateQuestion(
        state=state,
        intent=decision["intent"] if isinstance(decision, dict) else decision.intent,
        urgency=decision["urgency"] if isinstance(decision, dict) else decision.urgency,
    )

    qid = question.question_id
    project["question_ids"][qid] = question.question

    if getattr(question, "parent_question_id", None) is not None:
        project["parent_questions"][qid] = question.parent_question_id
    elif state.get("active_question_id") and state["active_question_id"] != qid:
        project["parent_questions"][qid] = state["active_question_id"]
    else:
        project["parent_questions"][qid] = qid

    root = project["parent_questions"][qid]
    if root != qid:
        project["followup_count"].setdefault(root, 0)
        project["followup_count"][root] += 1

    project["followup_count"].setdefault(qid, 0)

    state["active_question_id"] = qid
    return state


def node2_answer_input(state: Dict[str, Any]) -> Dict[str, Any]:
    project = state["projects"][state["active_project_id"]]
    q = project["question_ids"][state["active_question_id"]]

    state["turn_index"] += 1
    state["last_answer"] = input(f"\nQ: {q}\nA: ")
    return state


def node3_answer_analysis(state: Dict[str, Any]) -> Dict[str, Any]:
    if not state.get("active_project_id"):
        state["active_project_id"] = next(iter(state["projects"].keys()))

    project = state["projects"][state["active_project_id"]]
    qid = state["active_question_id"]
    question = project["question_ids"][qid]
    answer = state["last_answer"]

    res = b.AnalyzeAnswer(question=question, answer=answer, state=state)

    # Depending on b's return shape we adapt
    analysis = getattr(res, "analysis", res.get("analysis") if isinstance(res, dict) else None)
    pastContext = getattr(res, "pastContext", None)
    decision = getattr(res, "decision", None)

    project["per_question_answer_analysis"][qid] = analysis

    if pastContext:
        project["overall_analysis"]["weak_areas"] = getattr(pastContext, "weak_areas", [])
        project["overall_analysis"]["strong_areas"] = getattr(pastContext, "strong_areas", [])
        project["overall_analysis"]["unanswered_concepts"] = getattr(pastContext, "unanswered_concepts", [])
        project["overall_analysis"]["coverage_score"] = getattr(pastContext, "coverage_score", 0.0)

    state["decision"] = decision if decision is not None else {"intent": "MoveOn", "urgency": 0.1, "confidence": 0.5, "rationale": "default"}

    # Stage transitions
    old_stage = state.get("stage")
    intent = state["decision"]["intent"] if isinstance(state["decision"], dict) else state["decision"].intent

    if state.get("stage") == "FollowUp" and intent == "MoveOn":
        state["stage"] = "DeepDive"
    elif state.get("stage") == "Intro" and intent in ["Challenge", "Clarify"]:
        state["stage"] = "FollowUp"
    else:
        state["stage"] = "DeepDive"

    if intent == "SwitchProject":
        state["projects_done"][state["active_project_id"]] = True
        state["active_project_id"] = None
        state["active_question_id"] = None

        for proj_id, proj_state in state["projects"].items():
            if not state["projects_done"].get(proj_id, False):
                state["active_project_id"] = proj_id
                state["active_question_id"] = None
                state["stage"] = "Intro"
                state["decision"] = {"intent": "ProbeDepth", "urgency": 0.3, "confidence": 0.6, "rationale": f"Starting interview for {proj_state['name']}"}
                break

    if state["turn_index"] >= state["max_turns"]:
        state["decision"] = {"intent": "WrapUp", "urgency": 1.0, "confidence": 1.0, "rationale": "Max turns reached"}

    return state


def node4_final_performance_analysis(state: Dict[str, Any]) -> None:
    final_report = b.FinalAnalysis(state)
    print("\n===== FINAL ANALYSIS AND RECOMMENDATIONS =====\n")
    print(final_report)


# Graph compilation helper (kept lightweight here)
from .graph import StateGraph, END

graph = StateGraph()
graph.add_node("question_generator", node1_question_generator)
graph.add_node("answer_input", node2_answer_input)
graph.add_node("answer_analysis", node3_answer_analysis)
graph.add_node("final_analysis", node4_final_performance_analysis)

graph.add_edge("question_generator", "answer_input")
graph.add_edge("answer_input", "answer_analysis")


def route_from_analysis(state):
    intent = state["decision"]["intent"] if isinstance(state["decision"], dict) else state["decision"].intent
    if intent == "WrapUp":
        return "final_analysis"
    if intent == "SwitchProject":
        return "question_generator"
    return "question_generator"

graph.add_conditional_edges("answer_analysis", route_from_analysis, {"final_analysis": "final_analysis", "question_generator": "question_generator"})

graph.add_edge("final_analysis", END)

graph.set_entry_point("question_generator")

compiled_graph = graph.compile()


def initialise(projects):
    project_states = {}
    projects_done = {}

    for idx, proj in enumerate(projects):
        pid = f"project_{idx}"
        project_states[pid] = {
            "name": proj.name,
            "description": proj.description if hasattr(proj, "description") else [],
            "claimed_stack": proj.tech_stack if hasattr(proj, "tech_stack") else [],
            "complexity": getattr(proj, "complexity", 0),
            "question_ids": {},
            "followup_count": {},
            "parent_questions": {},
            "per_question_answer_analysis": {},
            "overall_analysis": {
                "weak_areas": [],
                "strong_areas": [],
                "unanswered_concepts": getattr(proj, "tech_stack", []).copy(),
                "coverage_score": 0.0,
            },
        }
        projects_done[pid] = False

    initial_state = {
        "stage": "Intro",
        "turn_index": 0,
        "max_turns": 20,
        "max_followups_per_question": 3,
        "max_questions_per_project": 6,
        "projects_done": projects_done,
        "active_project_id": next(iter(project_states.keys())),
        "active_question_id": None,
        "projects": project_states,
        "decision": {"intent": "ProbeDepth", "urgency": 0.3, "confidence": 0.6, "rationale": "Initial probing"},
        "last_answer": None,
    }

    return initial_state


if __name__ == "__main__":
    from resumeMD import convert_resume_to_markdown

    file_path = "Primary_revised2.pdf"
    markdown = convert_resume_to_markdown(file_path)
    if markdown:
        projects = b.ExtractProjects(markdown)
        projects.sort(key=lambda x: getattr(x, "complexity", 0), reverse=True)
        if not projects:
            print("No projects found.")
            exit(1)
        initial_state = initialise(projects)
        final_state = compiled_graph.invoke(initial_state)
        print("\n===== INTERVIEW COMPLETE =====\n")
    else:
        print("Markdown Conversion Failed.")
