# AI Interview Trainer

Practice a job interview with Alex, an AI interviewer. Pick a role and level, upload your resume if you like, talk through the interview, and get an honest hiring report.

Built with **Python, FastAPI and the Claude API** (structured outputs), with a plain JavaScript frontend.

## Features

- **8 IT roles**: ML Engineer, Data Scientist, Data Analyst, Backend, Frontend, QA / Game Tester, DevOps, Product Manager
- **6 other roles**: Sales, Marketing, Customer Support, Accounting, HR and Recruiting, Office Administration
- **Your own role**: type any job title or paste a job posting, and Claude prepares the skills and questions (needs an API key)
- **5 levels** from Intern to Lead (Trainee to Head outside IT), and 4 formats: technical, behavioral, mixed, system design
- **Resume upload** (PDF, DOCX, TXT, MD), so Alex asks about your real projects and checks the skills you claim
- **A different interview every time**: a bank of 456 questions by role and level, varied ways of asking, and no repeats from your saved interviews
- **A live interview**: follow-ups on weak answers, harder questions after strong ones, and optional live notes and scores
- **No free passes**: random letters or off-topic replies do not count, and the third one ends the interview
- **Hiring report**: verdict, scorecard, key moments with quotes, claimed skills compared with your answers, and a practice plan
- **Saved interviews**: reopen a report, continue an unfinished interview, download it as text or delete it
- **Video call**: talk to Alex out loud with your camera on, interrupt, and solve a short Python task in the same window. The spoken answers, the code and the test runs all count in the report
- **Coding practice**: 15 original Python problems with an editor and tests that run in your browser. After every run Alex says what went wrong, and gives hints when you ask, but never the solution
- **Settings**: interview language (English, Russian, Polish, Kazakh), length (5, 9 or 12 answers), friendly, neutral or strict Alex, theme, text size, live notes, timer, and reading questions aloud
- **Demo mode** without an API key: fixed questions and simple follow-ups, with no made-up scores

## Quick start

```bash
python -m venv .venv
source .venv/bin/activate       # Windows: .venv\Scripts\activate
pip install -e ".[dev]"
cp .env.example .env            # Windows: copy .env.example .env
uvicorn app.main:app --env-file .env
```

Put your Anthropic API key in `.env`, or leave it empty for demo mode. Open http://localhost:8000. API docs are at http://localhost:8000/docs.

## Privacy

- The server stores nothing. Resumes are read in memory, and each request carries the whole interview.
- Interviews are saved in the browser's local storage, and saving can be turned off in Settings. Unfinished ones include the profile so they can be continued. It is removed from the saved copy once the report is ready.
- The profile stays in the browser's local storage until "Clear my details" is pressed.
- Emails, links and phone numbers are removed from uploaded files. Names and addresses are not detected, so the extracted text is shown for editing first.
- With an API key set, the profile and answers are sent to the Claude API.

## How it works

| Method | Path | Purpose |
|---|---|---|
| GET | `/api/options` | Roles, levels, formats, lengths, languages and styles |
| POST | `/api/resume` | Turn a resume file into text |
| POST | `/api/role` | Skills and questions for a job that is not in the list |
| POST | `/api/interview/turn` | Next interviewer message, from the setup and transcript |
| POST | `/api/interview/report` | Hiring report |
| GET | `/api/coding/problems` | Problems with their tests |
| POST | `/api/coding/coach` | Alex's comment on a test run, or the next hint |
| GET | `/api/health` | Status and mode (`claude` or `demo`) |

```
app/
  catalog.py        Roles, levels, interview plans
  question_bank.py  Questions by role, stage and difficulty
  planner.py        Picks a different set of questions for each interview
  models.py         Pydantic schemas, also used as structured-output schemas
  problems.py       Coding problems, tests and demo hints
  coach.py          Alex's rules for coding help
  resume.py         PDF, DOCX and text parsing
  nonsense.py       Keyboard-mashing check for demo mode
  interviewer.py    ClaudeInterviewer and DemoInterviewer behind one interface
  main.py           Routes and error handling
  static/           Frontend
tests/              pytest suite, no network needed
```

The model writes the questions and judgments, and the code keeps the guarantees: it decides the stage and when the interview ends, limits scores to the role's competencies, computes the overall score, and removes any quote the candidate did not actually say.

The call uses the browser's own speech recognition and voices. It works best in Chrome or Edge with headphones. Chrome sends the microphone sound to Google to turn it into text. The camera picture never leaves the browser. Without a microphone you can type during the call.

Solutions run in the browser with [Pyodide](https://pyodide.org), inside a web worker that is stopped after five seconds. The server never executes anyone's code. The first run downloads about 13 MB from the jsDelivr CDN. Only the tests decide that a problem is solved, and the server removes longer code from Alex's replies.

## Development

```bash
ruff check .
pytest -q
```

## Roadmap

- Public demo with rate limits
- Voice answers
- Progress over time
