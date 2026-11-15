#!/usr/bin/env python3
"""engagement_bot_finder.py — heuristic bot-like vs human-like session scoring.

Five independent signals are scored. BOT requires 6+ points; one signal alone
is SUSPICIOUS. Fewer than four turns returns INSUFFICIENT_DATA.

This is a heuristic, not proof of identity or automation. Timing and language
patterns can produce false positives, so callers should not use this result
as the sole basis for enforcement, rewards, or account decisions.
"""
from __future__ import annotations

import json
import math
import re
import sys
from collections import Counter
from dataclasses import dataclass, field
from typing import Any, Sequence


@dataclass(slots=True)
class Turn:
    text: str
    gap_seconds: float | None = None
    role: str = "user"


@dataclass
class Score:
    points: int = 0
    signals: list[str] = field(default_factory=list)

    def add(self, pts: int, name: str) -> None:
        self.points += pts
        self.signals.append(f"+{pts} {name}")


def _timing_variance(turns: Sequence[Turn]) -> tuple[int, str]:
    gaps = [
        t.gap_seconds
        for t in turns
        if t.gap_seconds is not None and math.isfinite(t.gap_seconds)
        and t.gap_seconds > 0
    ]
    if len(gaps) < 3:
        return 0, ""
    mean = sum(gaps) / len(gaps)
    if mean <= 0:
        return 0, ""
    variance = sum((gap - mean) ** 2 for gap in gaps) / len(gaps)
    cv = math.sqrt(variance) / mean
    if cv < 0.25:
        return 2, f"timing_variance cv={cv:.2f} (metronomic)"
    return 0, ""


def _length_variance(turns: Sequence[Turn]) -> tuple[int, str]:
    lengths = [len(t.text.strip()) for t in turns if t.text.strip()]
    if len(lengths) < 4:
        return 0, ""
    mean = sum(lengths) / len(lengths)
    if mean <= 0:
        return 0, ""
    cv = math.sqrt(sum((n - mean) ** 2 for n in lengths) / len(lengths)) / mean
    if cv < 0.30:
        return 2, f"length_variance cv={cv:.2f} (uniform)"
    return 0, ""


def _repetition_ratio(turns: Sequence[Turn]) -> tuple[int, str]:
    texts = [re.sub(r"\s+", " ", t.text.strip().lower()) for t in turns]
    texts = [text for text in texts if text]
    if len(texts) < 4:
        return 0, ""

    counts = Counter(texts)
    duplicates = sum(count - 1 for count in counts.values() if count > 1)
    ratio = duplicates / len(texts)
    if ratio > 0.30:
        return 2, f"repetition_ratio={ratio:.2f}"

    near_duplicate_pairs = 0
    token_sets = [set(text.split()) for text in texts]
    for i in range(len(token_sets)):
        for j in range(i + 2, len(token_sets)):
            a, b = token_sets[i], token_sets[j]
            union = a | b
            if union and len(a & b) / len(union) > 0.85:
                near_duplicate_pairs += 1

    if near_duplicate_pairs >= 2:
        return 2, f"near_duplicate_pairs={near_duplicate_pairs}"
    return 0, ""


def _mid_thought_corrections(turns: Sequence[Turn]) -> tuple[int, str]:
    pattern = re.compile(
        r"\b(wait|actually|no i mean|scratch that|i meant|oops|hold on)\b"
        r"|--\s|\.\.\.\s|\?\s+",
        re.IGNOREIGNORE,
    )
    hits = sum(1 for turn in turns if pattern.search(turn.text))
    if hits == 0 and len(turns) >= 5:
        return 1, "zero_self_corrections"
    return 0, ""


def _context_reuse(turns: Sequence[Turn]) -> tuple[int, str]:
    user_turns = [turn for turn in turns if turn.role == "user"]
    assistant_turns = [turn for turn in turns if turn.role == "assistant"]
    if len(user_turns) < 2 or len(assistant_turns) < 2:
        return 0, ""

    reuse_count = 0
    for user_turn in user_turns:
        user_tokens = set(user_turn.text.lower().split())
        if not user_tokens:
            continue
        for assistant_turn in assistant_turns:
            assistant_tokens = set(assistant_turn.text.lower().split())
            if len(user_tokens & assistant_tokens) / len(user_tokens) > 0.60:
                reuse_count += 1
                break

    if reuse_count >= 2:
        return 2, f"context_reuse_turns={reuse_count}"
    return 0, ""


def _coerce_turns(data: Any) -> list[Turn]:
    if not isinstance(data, list):
        raise ValueError("Input must be a JSON array of turn objects.")

    turns: list[Turn] = []
    for index, item in enumerate(data):
        if not isinstance(item, dict):
            raise ValueError(f"Turn {index} must be a JSON object.")

        text = item.get("text")
        if not isinstance(text, str):
            raise ValueError(f"Turn {index} requires a string 'text' field.")

        role = item.get("role", "user")
        if role not in {"user", "assistant"}:
            raise ValueError(f"Turn {index} role must be 'user' or 'assistant'.")

        gap = item.get("gap_seconds")
        if gap is not None:
            if isinstance(gap, bool) or not isinstance(gap, (int, float)):
                raise ValueError(f"Turn {index} gap_seconds must be numeric or null.")
            gap = float(gap)
            if not math.isfinite(gap) or gap < 0:
                raise ValueError(f"Turn {index} gap_seconds must be finite and non-negative.")

        turns.append(Turn(text=text, gap_seconds=gap, role=role))
    return turns


def score_session(turns: Sequence[Turn]) -> dict[str, Any]:
    if len(turns) < 4:
        return {
            "classification": "INSUFFICIENT_DATA",
            "points": 0,
            "signals": [],
            "turns": len(turns),
        }

    score = Score()
    for signal_fn in (
        _timing_variance,
        _length_variance,
        _repetition_ratio,
        _mid_thought_corrections,
        _context_reuse,
    ):
        points, name = signal_fn(turns)
        if points:
            score.add(points, name)

    if score.points >= 6:
        classification = "BOT"
    elif score.points >= 1:
        classification = "SUSPICIOUS"
    else:
        classification = "HUMAN"

    return {
        "classification": classification,
        "points": score.points,
        "signals": score.signals,
        "turns": len(turns),
    }


def main() -> int:
    try:
        data = json.load(sys.stdin)
        turns = _coerce_turns(data)
        print(json.dumps(score_session(turns), indent=2))
        return 0
    except (json.JSONDecodeError, ValueError) as exc:
        print(json.dumps({"error": str(exc)}), file=sys.stderr)
        return 2


if __name__ == "__main__":
    raise SystemExit(main())
