#!/usr/bin/env python3
"""Fail-closed behavior tests for the compliance stack.

These tests define expected behavior. They are NOT_RUN until wired to
real implementations. A test that passes against a mock is not a pass.
"""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
BOT_FINDER = ROOT / "tools" / "engagement_bot_finder.py"


def test_bot_finder_insufficient_data():
    """Fewer than 4 turns -> INSUFFICIENT_DATA, zero points."""
    turns = [{"text": "hi", "role": "user"}]
    result = subprocess.run(
        [sys.executable, str(BOT_FINDER)],
        input=json.dumps(turns),
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    data = json.loads(result.stdout)
    assert data["classification"] == "INSUFFICIENT_DATA"
    assert data["points"] == 0


def test_bot_finder_human_messy():
    """Messy human session with self-corrections and varied timing -> HUMAN."""
    turns = [
        {"text": "hey what's up", "role": "user", "gap_seconds": 2.1},
        {"text": "actually no wait, I meant the other thing", "role": "user", "gap_seconds": 4.7},
        {"text": "can you look at this?", "role": "user", "gap_seconds": 1.3},
        {"text": "sure, here's what I found", "role": "assistant", "gap_seconds": 0.8},
        {"text": "hmm, scratch that, try again", "role": "user", "gap_seconds": 3.2},
    ]
    result = subprocess.run(
        [sys.executable, str(BOT_FINDER)],
        input=json.dumps(turns),
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    data = json.loads(result.stdout)
    assert data["classification"] in {"HUMAN", "SUSPICIOUS"}


def test_bot_finder_bot_metronomic():
    """Uniform lengths, uniform gaps, no self-corrections -> BOT."""
    base = "x" * 40
    turns = [
        {"text": base, "role": "user", "gap_seconds": 2.0},
        {"text": base, "role": "user", "gap_seconds": 2.0},
        {"text": base, "role": "user", "gap_seconds": 2.0},
        {"text": base, "role": "user", "gap_seconds": 2.0},
        {"text": base, "role": "user", "gap_seconds": 2.0},
    ]
    result = subprocess.run(
        [sys.executable, str(BOT_FINDER)],
        input=json.dumps(turns),
        capture_output=True,
        text=True,
    )
    assert result.returncode == 0
    data = json.loads(result.stdout)
    assert data["classification"] == "BOT"
    assert data["points"] >= 6


def test_schemas_valid_json():
    """All schema files parse as JSON."""
    schemas = ROOT.glob("schemas/*.json")
    for schema in schemas:
        json.loads(schema.read_text())


if __name__ == "__main__":
    test_bot_finder_insufficient_data()
    test_bot_finder_human_messy()
    test_bot_finder_bot_metronomic()
    test_schemas_valid_json()
    print("ALL TESTS PASSED")
