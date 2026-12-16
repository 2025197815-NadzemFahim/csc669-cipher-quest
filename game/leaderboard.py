"""
Leaderboard: highest scores and fastest players.
Owner: Member 2

Saved to data/leaderboard.json. Each laptop keeps its own file, and git ignores it,
so scores from testing never cause merge conflicts.
"""

from pathlib import Path

FILE = Path(__file__).resolve().parent.parent / "data" / "leaderboard.json"


def load() -> list[dict]:
    """Return all saved entries, or [] if the file does not exist yet."""
    raise NotImplementedError("Leaderboard: load")


def add_entry(agent_name: str, difficulty: str, score: int, seconds: float) -> None:
    """Append one finished mission and save the file."""
    raise NotImplementedError("Leaderboard: add_entry")


def show_top(limit: int = 10) -> None:
    """Print the top scores, and the fastest players, per difficulty."""
    raise NotImplementedError("Leaderboard: show_top")
