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
