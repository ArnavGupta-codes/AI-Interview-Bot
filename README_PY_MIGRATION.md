# Python Migration Notes

This repository has an experimental Python port of the AI Interview Bot engine inspired by `arch.py`.

Key files:
- `engine/state.py` - typed state models (Pydantic)
- `engine/graph.py` - lightweight state graph runner
- `engine/nodes.py` - node implementations and compiled graph
- `clients/baml_adapter.py` - adapter to the `baml_client` (`b`) with a mock fallback
- `main.py` - small CLI runner

How to run:
- Install dependencies (use `pip install pydantic python-dotenv`)
- Run `python main.py <resume.pdf>`

Next steps:
- Port `modules/*.js` to Python and wire tests.
- Add `FastAPI` server if you want an HTTP API.
