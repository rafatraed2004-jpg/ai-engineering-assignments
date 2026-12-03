# Link shortener
This FastAPI service stores links in SQLite and redirects short codes.
- main.py: database and HTTP endpoints
- tests/test_main.py: behavior tests
- docs/TASKS.md: feature choices
Install: `pip install -r requirements.txt`. Run: `uvicorn main:app --reload`. Test: `pytest`.
Keep the API small; no accounts, UI rebuild or external services. Use parameterized SQL. Read the task, add a test, implement the smallest change and verify.
