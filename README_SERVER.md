# Server and Postman quickstart

This file explains how to run the FastAPI server and test it with curl/Postman.

Run server:
- python3 -m venv .venv && source .venv/bin/activate
- pip install -r requirements.txt (or: pip install fastapi uvicorn)
- uvicorn server:app --reload --port 8000

Endpoints:
- POST /interview/start
  - Body: { "projects": [{ "name":"demo","description":["d"],"tech_stack":["python"],"complexity":3 }] }
  - Response: { "interview_id": "...", "active_question": {"question_id":"...","question":"..."} }

- POST /interview/{id}/answer
  - Body: { "question_id": "q1", "answer": "My answer" }
  - Response: { "next_question": {...}, "decision": {...} } or { "final": "...", "decision": {...} }

- GET /interview/{id}/state
- GET /interview/{id}/final

Curl example:
- Start: curl -X POST http://localhost:8000/interview/start -H "Content-Type: application/json" -d '{"projects":[{"name":"demo","description":["d"],"tech_stack":["python"],"complexity":3}]}'
- Answer: curl -X POST http://localhost:8000/interview/<id>/answer -H "Content-Type: application/json" -d '{"question_id":"q_mock","answer":"My answer"}'
