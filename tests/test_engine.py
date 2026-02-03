import pytest
from engine.nodes import initialise


def test_initialise_creates_projects():
    class P: pass

    p = P()
    p.name = "demo"
    p.description = ["desc"]
    p.tech_stack = ["python"]
    p.complexity = 3

    state = initialise([p])
    assert state["active_project_id"] is not None
    assert len(state["projects"]) == 1
    pid = state["active_project_id"]
    assert state["projects"][pid]["name"] == "demo"
