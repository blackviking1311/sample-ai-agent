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
