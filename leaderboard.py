"""
Leaderboard Module
Stores and retrieves top hireability scores using a JSON file.
"""

import json
import os
import threading
from datetime import datetime
from dataclasses import dataclass

# Use HF persistent storage (/data) if available, else fall back to local
_DATA_DIR = "/data" if os.path.isdir("/data") else os.path.dirname(__file__)
LEADERBOARD_FILE = os.path.join(_DATA_DIR, "leaderboard.json")
MAX_ENTRIES = 20
_lock = threading.Lock()


@dataclass
class LeaderboardEntry:
    name: str
    score: float
    tier: str
    role: str
    timestamp: str


def _read_entries() -> list[dict]:
    """Read leaderboard entries from disk."""
    if not os.path.exists(LEADERBOARD_FILE):
        return []
    try:
        with open(LEADERBOARD_FILE, "r") as f:
            return json.load(f)
    except (json.JSONDecodeError, IOError):
        return []


def _write_entries(entries: list[dict]):
    """Write leaderboard entries to disk."""
    with open(LEADERBOARD_FILE, "w") as f:
        json.dump(entries, f, indent=2)


def get_leaderboard() -> list[dict]:
    """Return the current top 20, sorted by score descending."""
    with _lock:
        entries = _read_entries()
    return sorted(entries, key=lambda e: e["score"], reverse=True)[:MAX_ENTRIES]


def submit_score(name: str, score: float, tier: str, role: str) -> tuple[bool, str]:
    """
    Submit a score to the leaderboard.

    Returns (success, message).
    """
    name = name.strip()
    if not name:
        return False, "Please enter a display name."
    if len(name) > 30:
        return False, "Name must be 30 characters or less."
    if score <= 0:
        return False, "Run an analysis first before submitting."

    entry = {
        "name": name,
        "score": round(score, 1),
        "tier": tier,
        "role": role,
        "timestamp": datetime.now().strftime("%Y-%m-%d %H:%M"),
    }

    with _lock:
        entries = _read_entries()

        # Check if this name already has an entry — update if new score is higher
        existing = next((e for e in entries if e["name"].lower() == name.lower()), None)
        if existing:
            if score > existing["score"]:
                entries.remove(existing)
                entries.append(entry)
                entries = sorted(entries, key=lambda e: e["score"], reverse=True)[:MAX_ENTRIES]
                _write_entries(entries)
                return True, f"Score updated! {name}: {score:.1f}/100"
            else:
                return False, f"Your previous score ({existing['score']:.1f}) is higher. Keep trying!"

        entries.append(entry)
        entries = sorted(entries, key=lambda e: e["score"], reverse=True)[:MAX_ENTRIES]
        _write_entries(entries)

    # Check if they made it onto the board
    board = get_leaderboard()
    rank = next((i + 1 for i, e in enumerate(board) if e["name"].lower() == name.lower()), None)
    if rank:
        return True, f"You're #{rank} on the leaderboard! {name}: {score:.1f}/100"
    else:
        min_score = board[-1]["score"] if board else 0
        return False, f"Score {score:.1f} didn't make the top {MAX_ENTRIES}. You need >{min_score:.1f} to qualify."


def format_leaderboard_md() -> str:
    """Return the leaderboard as a markdown table."""
    entries = get_leaderboard()
    if not entries:
        return "*No scores submitted yet. Be the first!*"

    rows = ["| Rank | Name | Score | Tier | Role | Date |",
            "|:----:|:-----|------:|:-----|:-----|:-----|"]
    medals = {1: "🥇", 2: "🥈", 3: "🥉"}
    for i, e in enumerate(entries, 1):
        rank_display = medals.get(i, str(i))
        rows.append(
            f"| {rank_display} | {e['name']} | **{e['score']:.1f}** | {e['tier']} | {e['role']} | {e['timestamp']} |"
        )
    return "\n".join(rows)
