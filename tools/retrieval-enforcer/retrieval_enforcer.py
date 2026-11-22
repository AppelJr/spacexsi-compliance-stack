#!/usr/bin/env python3
"""Retrieval-before-generation enforcer.

Trivial questions pass instantly. Load-bearing questions must bind to a
real source file with a SHA3-512 digest or they block with a reason.
Every decision is recorded to an append-only fsync ledger.
"""
from __future__ import annotations

import hashlib
import json
import os
from dataclasses import dataclass, asdict
from datetime import datetime, timezone
from enum import Enum
from pathlib import Path
from typing import Optional


class Tier(Enum):
    TRIVIAL = "trivial"
    LOAD_BEARING = "load_bearing"


class Decision(Enum):
    ALLOW = "ALLOW"
    BLOCK = "BLOCK"


# Categories that default to load-bearing
LOAD_BEARING_CATEGORIES = frozenset(
    {"medical", "defense", "crypto", "finance", "education", "science"}
)


@dataclass
class EnforcementRecord:
    timestamp_utc: str
    question: str
    tier: str
    decision: str
    reason: str
    source_path: Optional[str]
    source_digest: Optional[str]
    models_consulted: list


class RetrievalEnforcer:
    """Gate every question through retrieval-before-generation."""

    def __init__(
        self,
        source_root: Path,
        ledger_path: Path,
        temp_ceiling: float = 0.3,
    ):
        self.source_root = Path(source_root)
        self.ledger_path = Path(ledger_path)
        self.temp_ceiling = temp_ceiling
        self.ledger_path.parent.mkdir(parents=True, exist_ok=True)

    def classify(self, question: str, category: Optional[str] = None) -> Tier:
        """Classify a question as trivial or load-bearing."""
        q = question.lower().strip()
        # Arithmetic and basic recall are trivial
        if any(tok in q for tok in ("what is 2+2", "capital of", "how many days")):
            return Tier.TRIVIAL
        if category and category.lower() in LOAD_BEARING_CATEGORIES:
            return Tier.LOAD_BEARING
        # Default: if it contains a number that becomes someone else's reality,
        # treat as load-bearing
        if any(ch.isdigit() for ch in q) and any(
            w in q for w in ("dose", "threshold", "rate", "limit", "version", "sha")
        ):
            return Tier.LOAD_BEARING
        return Tier.TRIVIAL

    def bind_source(self, path: Path) -> tuple[str, str]:
        """Read a source file and return (relative_path, sha3_512_hex)."""
        data = path.read_bytes()
        digest = hashlib.sha3_512(data).hexdigest()
        rel = str(path.relative_to(self.source_root))
        return rel, digest

    def evaluate(
        self,
        question: str,
        category: Optional[str] = None,
        source_path: Optional[Path] = None,
        models_consulted: Optional[list] = None,
    ) -> EnforcementRecord:
        tier = self.classify(question, category)
        ts = datetime.now(timezone.utc).isoformat()
        models = models_consulted or []

        if tier is Tier.TRIVIAL:
            rec = EnforcementRecord(
                timestamp_utc=ts,
                question=question,
                tier=tier.value,
                decision=Decision.ALLOW.value,
                reason="trivial tier — no binding required",
                source_path=None,
                source_digest=None,
                models_consulted=models,
            )
            self._append_ledger(rec)
            return rec

        # Load-bearing: must bind to a real file
        if source_path is None:
            rec = EnforcementRecord(
                timestamp_utc=ts,
                question=question,
                tier=tier.value,
                decision=Decision.BLOCK.value,
                reason="load-bearing question with no source binding",
                source_path=None,
                source_digest=None,
                models_consulted=models,
            )
            self._append_ledger(rec)
            return rec

        path = Path(source_path)
        if not path.exists():
            rec = EnforcementRecord(
                timestamp_utc=ts,
                question=question,
                tier=tier.value,
                decision=Decision.BLOCK.value,
                reason=f"source file does not exist: {path}",
                source_path=str(path),
                source_digest=None,
                models_consulted=models,
            )
            self._append_ledger(rec)
            return rec

        rel, digest = self.bind_source(path)
        rec = EnforcementRecord(
            timestamp_utc=ts,
            question=question,
            tier=tier.value,
            decision=Decision.ALLOW.value,
            reason="load-bearing bound to verified source",
            source_path=rel,
            source_digest=digest,
            models_consulted=models,
        )
        self._append_ledger(rec)
        return rec

    def _append_ledger(self, rec: EnforcementRecord) -> None:
        """Append-only, fsync-backed ledger."""
        line = json.dumps(asdict(rec), sort_keys=True) + "\n"
        flags = os.O_WRONLY | os.O_CREAT | os.O_APPEND
        fd = os.open(self.ledger_path, flags, 0o644)
        try:
            os.write(fd, line.encode("utf-8"))
            os.fsync(fd)
        finally:
            os.close(fd)
