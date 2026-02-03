from fastapi.testclient import TestClient
from server import app

client = TestClient(app)


def test_start_and_answer_flow():
    resp = client.post("/interview/start", json={"projects":[{"name":"demo","description":["d"],"tech_stack":["python"],"complexity":3}]})
    assert resp.status_code == 200
    data = resp.json()
    assert "interview_id" in data
    iid = data["interview_id"]
    q = data["active_question"]
    assert "question_id" in q

    # submit answer
    resp2 = client.post(f"/interview/{iid}/answer", json={"question_id": q["question_id"], "answer": "Test answer"})
    assert resp2.status_code == 200
    data2 = resp2.json()
    # either next_question or final should be present
    assert "next_question" in data2 or "final" in data2
