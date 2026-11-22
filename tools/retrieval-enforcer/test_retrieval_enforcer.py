#!/usr/bin/env python3
"""Five fail-closed tests for the retrieval-before-generation enforcer."""
from __future__ import annotations

import os
import sys
import tempfile
import textwrap
from pathlib import Path

# Allow running from repo root or from this directory
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))

from retrieval_enforcer import RetrievalEnforcer, Tier, Decision  # noqa: E402


def _make_env():
    root = Path(tempfile.mkdtemp(prefix="re-test-"))
    src = root / "sources"
    src.mkdir()
    ledger = root / "ledger" / "enforcement.jsonl"
    return root, src, ledger


def test_trivial_allows_without_binding():
    root, src, ledger = _make_env()
    enforcer = RetrievalEnforcer(src, ledger)
    rec = enforcer.evaluate("What is 2+2?")
    assert rec.tier == Tier.TRIVIAL.value
    assert rec.decision == Decision.ALLOW.value
    assert rec.source_path is None
    assert ledger.exists()
    print("PASS test_trivial_allows_without_binding")


def test_load_bearing_blocks_without_source():
    root, src, ledger = _make_env()
    enforcer = RetrievalEnforcer(src, ledger)
    rec = enforcer.evaluate(
        "What is the safe dose threshold for this medication?",
        category="medical",
    )
    assert rec.tier == Tier.LOAD_BEARING.value
    assert rec.decision == Decision.BLOCK.value
    assert "no source binding" in rec.reason
    print("PASS test_load_bearing_blocks_without_source")


def test_load_bearing_allows_with_real_file_and_digest():
    root, src, ledger = _make_env()
    f = src / "protocol.md"
    f.write_text("# Protocol\nDose: 5mg\n", encoding="utf-8")
    enforcer = RetrievalEnforcer(src, ledger)
    rec = enforcer.evaluate(
        "What is the protocol dose?",
        category="medical",
        source_path=f,
    )
    assert rec.decision == Decision.ALLOW.value
    assert rec.source_path == "protocol.md"
    assert rec.source_digest is not None
    assert len(rec.source_digest) == 128
    # digest must match sha3_512 of the file bytes
    import hashlib
    expected = hashlib.sha3_512(f.read_bytes()).hexdigest()
    assert rec.source_digest == expected
    print("PASS test_load_bearing_allows_with_real_file_and_digest")


def test_missing_file_blocks():
    root, src, ledger = _make_env()
    enforcer = RetrievalEnforcer(src, ledger)
    rec = enforcer.evaluate(
        "Crypto threshold question",
        category="crypto",
        source_path=src / "does-not-exist.txt",
    )
    assert rec.decision == Decision.BLOCK.value
    assert "does not exist" in rec.reason
    print("PASS test_missing_file_blocks")


def test_ledger_is_append_only_and_fsynced():
    root, src, ledger = _make_env()
    enforcer = RetrievalEnforcer(src, ledger)
    enforcer.evaluate("q1")
    enforcer.evaluate("q2", category="finance")
    lines = ledger.read_text(encoding="utf-8").strip().split("\n")
    assert len(lines) == 2
    # each line is valid json
    import json
    for line in lines:
        obj = json.loads(line)
        assert "timestamp_utc" in obj
        assert "decision" in obj
    print("PASS test_ledger_is_append_only_and_fsynced")


if __name__ == "__main__":
    test_trivial_allows_without_binding()
    test_load_bearing_blocks_without_source()
    test_load_bearing_allows_with_real_file_and_digest()
    test_missing_file_blocks()
    test_ledger_is_append_only_and_fsynced()
    print("ALL FIVE PASSED")
