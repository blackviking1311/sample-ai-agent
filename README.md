# CineMate — a small Gemini-only movie agent

A two-hour MCA workshop project with **three Python files, about 120 lines of
application code, one API key and four prompt-based tools**.

| File | Job |
| --- | --- |
| tools.py | Four focused prompts that call Gemini |
| agent.py | Lets Gemini choose a tool; the SDK handles function calls |
| app.py | A small Streamlit chat interface |

## Run

Use Python 3.12+ and a Gemini-enabled Google AI Studio key.

```bash
uv sync
cp .env.example .env
# Add your GOOGLE_API_KEY to .env.
uv run python -m streamlit run app.py
```

PowerShell copy command: `Copy-Item .env.example .env`.
Without uv, activate a virtual environment, then run:

```bash
python -m pip install -r requirements.txt
python -m streamlit run app.py
```

GOOGLE_API_KEY is preferred; GEMINI_API_KEY is also accepted. GEMINI_MODEL defaults
to gemini-flash-latest. GEMINI_TIMEOUT_SECONDS remains 3600 (one hour per request)
with automatic HTTP retries disabled. Google can still end a request earlier.
Restart the app after changing settings; New conversation clears chat memory.

## Try these

- “Recommend five movies for a relaxed Sunday evening.”
- “Suggest Hindi thrillers with minimal violence.”
- “Recommend science-fiction movies with a thoughtful story.”
- “Compare Inception and The Prestige for someone who enjoys mysteries.”
- “Give me a spoiler-free introduction to Dune (2021).”
- Follow up: “Make those recommendations suitable for a family.”

The interface lists tools actually executed under each answer. Genre suggestions
come from Gemini's general knowledge, not a catalogue query or live web search.
Exact ratings, runtimes and streaming availability are not verified. No movie
API, watchlist, database or account system is included.

## How it works

Gemini selects a Python function from its name, type hints and docstring. The
SDK executes it. That function calls Gemini with a focused, prewritten prompt,
and its answer returns to the selecting model to produce the final response.
An ordinary tool-backed answer therefore often uses **three model requests**:
route, focused tool prompt, final answer. This is a teaching example of prompt
orchestration; a production movie chatbot could answer many of these questions
with one request. These functions provide specialization, not verified evidence.

The SDK limits automatic function-calling rounds to three. An inner tool request
has no tools attached, preventing recursive tool selection. Conversation state
is temporary and belongs to the browser session.

## Teach and deploy

Use README_INSTRUCTOR.md for the two-hour schedule and complete copy-paste code.
AGENT_CAPABILITIES.md has current examples and limitations.

For Streamlit Community Cloud:

1. Put app.py, agent.py, tools.py and requirements.txt in a GitHub repository.
2. At https://share.streamlit.io/ choose Create app and use app.py as the entrypoint.
3. Enter secrets in Advanced settings or app Secrets:

```toml
GOOGLE_API_KEY = "your-gemini-key"
GEMINI_MODEL = "gemini-flash-latest"
GEMINI_TIMEOUT_SECONDS = "3600"
```

4. Deploy and test a genre request and a follow-up. Check sharing/access settings before distributing the URL.

Never commit .env or secrets.toml. Model requests consume the configured account's
quota. The Flash alias can change; select a model tested with your account before
class for predictable availability and behaviour.

## Checks

```bash
python -m unittest discover -s tests -v
```

Four offline tests cover prompt inputs, real tool traces, empty responses and the
installed SDK's automatic function-calling flow with mock HTTP. Streamlit startup
has also been checked locally. Live responses, accuracy and deployment need a
rehearsal using your own connection and account.

Google SDK reference: https://googleapis.github.io/python-genai/
