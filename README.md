# AI/ML Interview Trainer

Practice AI/ML engineering interviews with an AI interviewer. Pick a topic and level, answer generated questions, get each answer graded with strengths, gaps and a model answer, then see a report of your weak spots.

Built with **Python, FastAPI and the Claude API** (structured outputs), with a lightweight vanilla-JS frontend.

## Features

- **Question generation** for 8 topics (ML fundamentals, deep learning, NLP/transformers, LLMs, CV, MLOps, statistics, Python for ML) at junior, middle or senior level
- **AI grading** from 0 to 10, with concrete strengths, gaps and a concise model answer
- **Weak-spot report**: average score per topic, topics below 6/10 flagged, most frequent gaps ranked
- **Offline demo mode**: runs without an API key using a built-in question bank and a simple heuristic grader
- Fully tested: the LLM sits behind an interface, so tests run without network access

## Quick start

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
export ANTHROPIC_API_KEY=...   # optional; without it the app runs in offline mode
uvicorn app.main:app --reload
```

Open http://localhost:8000. Interactive API docs are at http://localhost:8000/docs.

## API

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/health` | Status and mode (`claude` or `offline`) |
| GET | `/api/topics` | Built-in topics |
| POST | `/api/questions` | Generate questions: `{topic, difficulty, count}` |
| POST | `/api/evaluate` | Grade an answer: `{question, answer}` |
| POST | `/api/report` | Build a weak-spot report from graded answers |

## Project layout

```
app/
  main.py           FastAPI routes and error handling
  llm.py            ClaudeTrainer (Claude API) and OfflineTrainer behind one interface
  analytics.py      Pure report logic (per-topic averages, weak spots, recurring gaps)
  models.py         Pydantic schemas, also used as structured-output schemas for Claude
  question_bank.py  Topics and offline questions
  static/index.html Single-page UI
tests/              pytest suite with a fake LLM
```

## Development

```bash
ruff check .
pytest -q
```

CI runs both on every push and pull request.

## Roadmap

- Persist sessions and track progress over time (SQLite)
- Adaptive interviews: ask follow-ups on weak answers
- Voice mode (speech-to-text answers)
- Deploy a public demo
