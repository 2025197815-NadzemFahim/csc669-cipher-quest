"""
Leaderboard: highest scores and fastest players.
Owner: Member 2

Saved to data/leaderboard.json. Each laptop keeps its own file, and git ignores it,
so scores from testing never cause merge conflicts.
Scores are compared inside one difficulty level, because Hard has more questions than Easy.
"""

import json
from pathlib import Path

FILE = Path(__file__).resolve().parent.parent / "data" / "leaderboard.json"


def load() -> list[dict]:
    """Return all saved missions, or [] if there is no file yet or it cannot be read."""
    try:
        entries = json.loads(FILE.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []
    return entries if isinstance(entries, list) else []


def add_entry(agent_name: str, difficulty: str, score: int, seconds: float) -> dict:
    """Save one finished mission and return it, so the last screen can point at it."""
    entry = {"name": agent_name, "level": difficulty, "score": score, "seconds": round(seconds, 1)}
    entries = load() + [entry]
    FILE.parent.mkdir(exist_ok=True)
    FILE.write_text(json.dumps(entries, indent=2), encoding="utf-8")
    return entry


def highest_scores(difficulty: str) -> list[dict]:
    """Best score first. With equal scores, the faster player is ahead."""
    entries = [entry for entry in load() if entry["level"] == difficulty]
    return sorted(entries, key=lambda entry: (-entry["score"], entry["seconds"]))


def fastest_players(difficulty: str) -> list[dict]:
    """Shortest time first. Only missions with points count, so rushing with wrong answers does not win."""
    entries = [entry for entry in load() if entry["level"] == difficulty and entry["score"] > 0]
    return sorted(entries, key=lambda entry: (entry["seconds"], -entry["score"]))
