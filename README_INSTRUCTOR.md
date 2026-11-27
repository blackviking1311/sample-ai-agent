# CineMate — Ankit's two-hour teaching guide

This version has three application files and about 120 lines of Python. One
Gemini key is enough. No movie-data accounts, manual JSON schemas, database,
watchlist or hand-written tool execution loop are required.

The tools are prompt wrappers: Gemini chooses a function, Python runs it, and
that function calls Gemini with a focused instruction. Google's SDK manages the
function-calling loop. Explain that this demonstrates orchestration, not factual
verification. A simpler chatbot could answer many questions in a single call.

## Before class

- Prepare Python 3.12+, dependencies and a working Gemini API key on the lab machines.
- Rehearse one live genre request and one follow-up with the exact model you will use.
- Have students work in pairs. Keep these finished files ready as catch-up checkpoints.
- Prepare GitHub/Streamlit accounts beforehand if students will deploy individually.
- Keep real API keys off the projector and out of repositories.
- Verify account quota: a tool-backed answer often makes three model calls.

## The 120-minute plan

| Minutes | Activity | Student checkpoint |
| --- | --- | --- |
| 0–10 | Show the finished app and a genre request | See the executed tool name |
| 10–25 | Explain model, prompt, function, agent and memory | Trace one request verbally |
| 25–40 | Set up credentials and run one direct Gemini call | First model response |
| 40–65 | Paste and explain tools.py | Call a prompt tool directly |
| 65–85 | Paste and explain agent.py | SDK chooses a tool |
| 85–90 | Short break / catch-up | Everyone has working files |
| 90–105 | Paste the supplied app.py | Working browser chat |
| 105–115 | Deploy the prepared project | Hosted URL or instructor demo |
| 115–120 | One student change and recap | Explain tool routing and limits |

Protect the last 15 minutes. If a pair falls behind, provide the finished files.
For deployment account delays, demonstrate your predeployed version while they
finish locally. Do not spend the session creating accounts or debugging installs.

## Step 1 — installation and credentials

Create a folder and open it in your editor. Create requirements.txt:

```text
google-genai>=1.55,<4
python-dotenv>=1.0,<2
streamlit>=1.40,<2
```

In the terminal, create a virtual environment:

```bash
python -m venv .venv
```

Activate on macOS/Linux:

```bash
source .venv/bin/activate
```

Or on Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

Then install:

```bash
python -m pip install -r requirements.txt
```

For the supplied uv project, `uv sync` replaces these environment/install steps.
Use one approach consistently. Create a .env file and replace the key placeholder:

```dotenv
GOOGLE_API_KEY=your-gemini-api-key
GEMINI_MODEL=gemini-flash-latest
GEMINI_TIMEOUT_SECONDS=3600
```

Get a Gemini-enabled key at https://aistudio.google.com/apikey. GEMINI_API_KEY
is also accepted. GEMINI_TIMEOUT_SECONDS stays at the requested one-hour client
limit; Google can return a server-side timeout sooner. HTTP retries are disabled.
Changing the model requires one your account can access. The Flash alias can
change, so rehearse before class and pin a tested model ID if desired.

Create .gitignore before committing:

```gitignore
.env
.venv/
__pycache__/
.streamlit/secrets.toml
```

### First response checkpoint

Create a temporary first_call.py, paste this and run `python first_call.py`.
This checkpoint is optional if the finished app already works on every machine.

```python
import os
from dotenv import load_dotenv
from google import genai

load_dotenv()
key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
with genai.Client(api_key=key) as client:
    response = client.models.generate_content(
        model=os.getenv("GEMINI_MODEL", "gemini-flash-latest"),
        contents="Explain an AI agent in two sentences.",
    )
    print(response.text)
```

Say: “This is one model call. Next we give the model functions it can choose.”

## Step 2 — tools.py

Create tools.py. Paste the complete file below. It defines four functions inside
a factory so they share the client, model and activity list without globals.

Explain only these pieces:

- The prewritten task tells Gemini how to specialize its answer.
- Function names, type hints and docstrings help Gemini select a tool.
- activity.append records execution; it does not simulate a tool call.
- The inner Gemini request has no tools, so it cannot recursively choose tools.

```python
"""Four prompt-based tools. Each asks Gemini for a focused movie response."""

RULES = """Use general movie knowledge; you have no live movie database.
Never invent exact IMDb ratings or current streaming availability. If facts or
runtimes are uncertain, say so. Keep answers short and spoiler-free."""


def build_tools(client, model, activity):
    def ask(name, task, request):
        activity.append(name)  # Show the actual tool used in the interface.
        result = client.models.generate_content(
            model=model, contents=request,
            config={"system_instruction": f"{RULES}\n{task}"},
        )
        return result.text or "The movie tool returned no answer."

    def recommend_movies(request: str) -> str:
        """Suggest movies based on the user's mood, language and preferences."""
        return ask("recommend_movies", "Suggest up to five movies and briefly explain each choice.", request)

    def recommend_by_genre(genre: str, preferences: str = "") -> str:
        """Suggest movies in a genre, optionally considering language or mood; no live search."""
        return ask("recommend_by_genre", "Suggest up to five movies in the requested genre. Explain why each fits.",
                   f"Genre: {genre}\nOther preferences: {preferences}")

    def compare_movies(request: str) -> str:
        """Compare named movies and recommend one based on the user's preferences."""
        return ask("compare_movies", "Compare the named movies in a small table, then suggest one. Do not claim verified ratings or runtimes.", request)

    def explain_movie(title: str) -> str:
        """Give a short spoiler-free introduction to a named movie."""
        return ask("explain_movie", "Introduce this movie without plot twists or spoilers. Clarify if the title is ambiguous.", title)

    return [recommend_movies, recommend_by_genre, compare_movies, explain_movie]
```

### Tool checkpoint

In a temporary tool_check.py, run this before building the agent:

```python
import os
from dotenv import load_dotenv
from google import genai
from tools import build_tools

load_dotenv()
key = os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY")
with genai.Client(api_key=key) as client:
    activity = []
    functions = build_tools(client, os.getenv("GEMINI_MODEL", "gemini-flash-latest"), activity)
    print(functions[1](genre="thriller", preferences="Hindi, minimal violence"))
    print("Executed:", activity)
```

Expected: movie suggestions plus recommend_by_genre in the activity list. The
specific titles are not fixed. We have called a function ourselves at this point.

## Step 3 — agent.py

Create agent.py. Now let Gemini choose the function. Do not teach the SDK's
internal implementation; explain the sequence: model requests a function, SDK
executes Python, function calls the model, result returns to the selecting model.

```python
"""Gemini chooses a Python tool; Google's SDK handles the tool-calling loop."""

from google import genai
from tools import RULES, build_tools


def create_agent(api_key, model="gemini-flash-latest", timeout_seconds=3600):
    client = genai.Client(api_key=api_key, http_options={
        "timeout": int(timeout_seconds) * 1000, "retry_options": {"attempts": 1},
    })
    activity = []
    chat = client.chats.create(model=model, config={
        "system_instruction": f"""You are CineMate, a friendly movie assistant. {RULES}
Use recommend_by_genre for genre requests, recommend_movies for general suggestions,
compare_movies for comparisons, and explain_movie for introductions.
Ask for clarification when needed. Pass relevant conversation context to the tool.
Report tool failures honestly. Answer greetings directly. Stay within movie topics.
Do not claim to have searched a database, verified facts, or saved a watchlist.""",
        "tools": build_tools(client, model, activity),
        "automatic_function_calling": {"maximum_remote_calls": 3},
    })
    return chat, activity
```

### Agent checkpoint

In a temporary agent_check.py, run:

```python
import os
from dotenv import load_dotenv
from agent import create_agent

load_dotenv()
chat, activity = create_agent(
    os.getenv("GOOGLE_API_KEY") or os.getenv("GEMINI_API_KEY"),
    os.getenv("GEMINI_MODEL", "gemini-flash-latest"),
)
print(chat.send_message("Suggest five Hindi thrillers with minimal violence.").text)
print("Executed:", activity)
```

Ask: “Did we call recommend_by_genre here? Who decided to use it?”
The SDK performs that function dispatch. maximum_remote_calls bounds automatic
function-calling rounds. Each selected prompt tool makes its own extra model call.

## Step 4 — app.py

Create app.py. Treat the UI as supplied code; the learning objective is tool
selection. Explain session_state for memory, send_message for the agent request,
and the displayed list of functions actually executed.

```python
"""Run with: python -m streamlit run app.py"""
import os

import streamlit as st
from dotenv import load_dotenv
from agent import create_agent

load_dotenv()
st.set_page_config(page_title="CineMate", page_icon="🎬")
st.title("🎬 CineMate")
st.caption("Movie suggestions powered by Gemini. No live database; movie facts may be inaccurate.")


def setting(name, default=""):
    if os.getenv(name):
        return os.environ[name]
    try:
        return st.secrets.get(name, default)
    except FileNotFoundError:
        return default


key = setting("GOOGLE_API_KEY") or setting("GEMINI_API_KEY")
if not key:
    st.info("Add GOOGLE_API_KEY to .env or your hosted app secrets, then restart the app.")
    st.stop()

if "movie_agent" not in st.session_state:
    try:
        chat, activity = create_agent(key, setting("GEMINI_MODEL", "gemini-flash-latest"),
                                      setting("GEMINI_TIMEOUT_SECONDS", "3600"))
        st.session_state.movie_agent = chat
        st.session_state.activity = activity
        st.session_state.messages = []
    except Exception as exc:
        st.error(str(getattr(exc, "message", exc)).replace(key, "[redacted]")[:1000])
        st.stop()

if st.button("New conversation"):
    del st.session_state.movie_agent
    st.rerun()
st.write("Try: Suggest five Hindi thrillers, or compare Inception and The Prestige.")
for message in st.session_state.messages:
    with st.chat_message(message["role"]):
        st.markdown(message["content"])
        if message.get("tools"):
            st.caption("Tools used: " + ", ".join(message["tools"]))

if question := st.chat_input("What would you like to watch?"):
    with st.chat_message("user"):
        st.markdown(question)
    st.session_state.activity.clear()
    try:
        with st.spinner("CineMate is thinking…"):
            response = st.session_state.movie_agent.send_message(question)
            if not response.text:
                raise RuntimeError("Gemini returned no answer. Please try again.")
        st.session_state.messages.extend([
            {"role": "user", "content": question},
            {"role": "assistant", "content": response.text, "tools": list(st.session_state.activity)},
        ])
        st.rerun()
    except Exception as exc:
        st.error(str(getattr(exc, "message", exc)).replace(key, "[redacted]")[:1000])
```

Launch from the folder containing all three files:

```bash
python -m streamlit run app.py
```

Or, with uv:

```bash
uv run python -m streamlit run app.py
```

Open the local URL printed in the terminal. This is not a hosted deployment yet.

## Step 5 — the five-minute demo

1. “Suggest five Hindi thrillers with minimal violence.”
2. Point to Tools used: recommend_by_genre.
3. “Compare the first two for a mystery fan.” Explain how context reaches the tool.
4. “Give me a spoiler-free introduction to the first one.”
5. Ask for an exact current IMDb rating. Explain why we cannot verify it without a data source.

A model may ask for clarification or choose a different suitable tool. Judge
whether the actual tool is appropriate, not exact wording or a memorized title list.

## Step 6 — deployment (10 minutes)

1. Commit app.py, agent.py, tools.py and requirements.txt to a GitHub repository.
2. Sign in at https://share.streamlit.io/ and choose Create app.
3. Select the repository and branch; main file is app.py.
4. Add these values privately in Advanced settings / app Secrets:

```toml
GOOGLE_API_KEY = "your-real-gemini-key"
GEMINI_MODEL = "gemini-flash-latest"
GEMINI_TIMEOUT_SECONDS = "3600"
```

5. Deploy and test the hosted URL with a genre request and a follow-up.
6. Check sharing/access settings before handing out the URL. Usage consumes your account quota.

Do not publish .env. Omit local uv.lock from the minimal deployment copy if you
want requirements.txt to be its sole dependency specification. No deployment is
performed merely by running the app locally.

## Student exercise

Change the genre tool's prewritten prompt to return only three movies, each with
a one-line explanation. Run the same question and inspect the result.

If time remains, add a language preference to the question and explain why
explicit preferences help. Do not add another API or a database during this session.

## Quick troubleshooting

| Symptom | Next step |
| --- | --- |
| Missing module | Install requirements using the same Python interpreter that runs Streamlit |
| API key prompt | Configure GOOGLE_API_KEY in .env or hosted Secrets and restart |
| 400 / 403 | Read the displayed provider detail; check key/API restrictions and model settings |
| 404 | Choose a Gemini model your account can access |
| 429 | Check the project's API quota and request rate |
| 504 | Google ended the request; retry or use another available model. A one-hour client limit cannot override Google's server deadline |
| Wrong or made-up movie facts | Explain the lack of a live database; revise the prompt or verify independently |
| Chat remembers an old preference | Use New conversation |
| No tool shown | Greetings or clarification may need no tool; try a specific genre request |

## What students should understand at the end

- A prompt-based tool is still a Python function; it does not become a verified data source.
- The agent chooses tools; the SDK runs them and manages the conversation.
- This example uses multiple model requests to teach routing and specialization.
- Genre recommendations are model suggestions, not a live catalogue search.
- Session memory ends when the session is lost or a new conversation begins.

## Verification

Four offline tests check prompt inputs, actual activity records, empty responses,
and the installed SDK's automatic tool-call flow with mock HTTP. The Streamlit
startup check also passes. Live API responses and deployment still require a
rehearsal on your account and network. No offline language model is bundled.

Run checks with `python -m unittest discover -s tests -v`.

References: https://googleapis.github.io/python-genai/ and
https://docs.streamlit.io/deploy/streamlit-community-cloud/deploy-your-app
