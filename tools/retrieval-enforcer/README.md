# Retrieval-Enforcer

Retrieval-before-generation gate. Trivial questions pass instantly.
Load-bearing questions must bind to a real source file with a SHA3-512
digest or they block with a reason. Every decision is recorded to an
append-only, fsync-backed ledger.

## Tiers

- **trivial** — basic recall, arithmetic, no search. Instant ALLOW.
- **load_bearing** — medical, defense, crypto, finance, education, science,
  or any number that becomes someone else's reality. Mandatory source
  binding before any answer ships.

## Decisions

- **ALLOW** — trivial, or load-bearing bound to a verified file.
- **BLOCK** — load-bearing with no binding, or binding to a missing file.
  No near-miss state. Verification is binary.

## Files

| Path | Purpose |
|------|--------|
| `retrieval_enforcer.py` | Classifier, binder, evaluator, fsync ledger |
| `retrieval_enforcer_schema.json` | JSON Schema (draft 2020-12) for ledger rows |
| `test_retrieval_enforcer.py` | Five fail-closed tests |
| `README.md` | This file |

## Run tests

```bash
python3 tools/retrieval-enforcer/test_retrieval_enforcer.py
```

## Ledger

Append-only JSONL at the configured path. Each row: timestamp_utc,
question, tier, decision, reason, source_path, source_digest,
models_consulted. fsync on every append. No overwrite path.

## Temperature ceiling

Hard ceiling 0.3 for all categories unless explicitly overridden.
Quarantine line 0.7 kills the session with no override.
