# What the simplified CineMate can answer

CineMate now uses Gemini only. Its tools are prewritten prompts rather than movie
database lookups. It can suggest films by genre, mood and language from general
model knowledge; it does not perform live catalogue or web searches.

| Question type | Example | Tool |
| --- | --- | --- |
| General recommendations | “Suggest five movies for a relaxed Sunday evening.” | recommend_movies |
| Mood or language preferences | “Recommend feel-good Hindi movies.” | recommend_movies |
| Genre recommendations | “Suggest Hindi thrillers with minimal violence.” | recommend_by_genre |
| Genre plus preferences | “Recommend thoughtful science-fiction films; avoid horror.” | recommend_by_genre |
| Comparisons | “Compare Inception and The Prestige for a mystery fan.” | compare_movies |
| Spoiler-free introduction | “What is Dune (2021) about, without spoilers?” | explain_movie |
| Follow-up preferences | “Make those suggestions suitable for a family.” | Chosen using conversation context |

## Current limits

- Suggestions and facts come from Gemini's general knowledge and may be inaccurate or outdated.
- No verified IMDb/TMDB ratings, precise runtime checks, live movie search or streaming-provider availability.
- Runtime preferences may guide suggestions, but they are not checked against an authoritative source. Verify any hard time limit yourself.
- Family suitability and content descriptions are model suggestions; check the actual film's content guidance before watching.
- The app is instructed to avoid spoilers and inventing ratings, but this is a model instruction, not a factual guarantee.
- No watchlist, saved library, database or export feature.
- Conversation memory lasts for the browser session. New conversation clears it.

## Two-hour workshop demo

1. “Suggest five Hindi thrillers with minimal violence.”
2. Check the displayed tool name: recommend_by_genre.
3. “Compare the first two for someone who prefers mysteries.”
4. “Give me a spoiler-free introduction to your recommendation.”

Ask students which Python function ran, which prompt it used, and why its answer
is not the same as evidence from a verified movie database.
