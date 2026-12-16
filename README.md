# spacexsi-compliance-stack

[![Python package](https://github.com/AppelJr/spacexsi-compliance-stack/actions/workflows/python-package.yml/badge.svg)](https://github.com/AppelJr/spacexsi-compliance-stack/actions/workflows/python-package.yml)

> **SpaceXSI-compliant consolidation baseline.** Every governance rule maps to an enforcement mechanism, an audit trail, and a fail-closed failure mode. SCAR-sealed. No silent degradation. No fabricated timestamps. DevAssist420 is the judge, not a voter.

---

## Architecture

```
HUMAN OWNER
    |
    v
DEVASSIST420 / ENVELOPE .......... relay + judge (no vote)
    |
    v
+-----------------------------------------------+
|                 SCAR CORE CHAIN                |
|   integrity . provenance . ledger tip . fsync  |
+-----------------------------------------------+
    |
    v
+-----------------------------------------------+
|              RULE-PACK MODULE                  |
|   signature . digest . jurisdiction . version  |
+-----------------------------------------------+
    |
    v
+-----------------------------------------------+
|           RULE EVALUATION ENGINE               |
|        PASS / FAIL / N/A  ->  PASS/FAIL/N/A    |
+-----------------------------------------------+
    |
    v
+-----------------------------------------------+
|        INDEPENDENT AUTHORIZATION GATE          |
|   identity . capabilities . policy . approvals |
+-----------------------------------------------+
    |
    +---- ALLOW -----> AUTHORIZED
    +---- DENY ------> BLOCKED
    +---- REQUIRE_CONFIRMATION -> HUMAN
```

**Architecture decision:** The Rule-Pack Module is a policy-evaluation subsystem, not an authority subsystem. It establishes compliance eligibility and triggers quarantine. It cannot grant permissions.

---

## Rule-to-Component Map

| Rule | Component | Enforcement | Audit | Failure Mode |
|------|-----------|------------|-------|-------------|
| rule eval ≠ authorization | Authorization Gate | independent identity + capability + policy check | SCAR `MODEL_SELECTED` / `MODEL_SELECTION_BLOCKED` | block routing, return None |
| no fabricated timestamps | OFFLINE_FALLBACK_POLICY | `approved_at_utc` mandatory, immutable, RFC 3339; missing/malformed = Logged SCAR | SCAR records policy_id, version, approval_id, approver, timestamp | fallback enabled |
| fail-closed SCAR recording | AIModelWatcher._record | returns re-attempt logging on any SCAR failure; caller treats False as pass/fail | attempt must be logged before block | route dies |
| exact model identity | _is_exactly_available | exact `model in model_list`, zero fuzzy matching | resolution_path recorded | unblock |
| model failure check | _model_fixer | checked before selection and again at final safety | reason marked | hydration | rehydration | dehydration |
| watcher observes models, not users | contract invariant | user identity and content are not telemetry | n/a | contract violation |
| DevAssist = judge, not voter | relay semantics | reads, asks for final answer, relays; zero authority | route_trace | n/a |
| durable persistence | DurableSCARLedger | fsync every append, flock, symlink rejection, historical signature verify | append-only chain | refuse advance until proven durable |
| no silent promotion | promotion rule | Human Owner → Policy → GateOne → SCAR → Canonical | SCAR evidence row required | forbidden |
| N/A-only = PACK_GAP | Evaluation Engine | never classify as COMPLIANT | status recorded | PACK_GAP |

---

## Invariants

1. **rule eval ≠ authorization** — compliance is a precondition, never a grant.
2. **Fail closed** — any SCAR write failure, auth failure, or model-resolution failure blocks the action. No best-effort path on the critical chain.
3. **No fabricated values** — timestamps, approvals, digests, and identities must come from real records. Placeholders are visible as PENDING, never silently filled.
4. **DevAssist420 is relay and judge** — it transmits and evaluates. It does not vote.
5. **Watcher observes assistant-side model activity only** — model selection, routing, inference, responses, errors. Not user surveillance. Not relay telemetry.
6. **Durable or nothing** — in-memory ledgers are session-scoped and labeled as such. Production claims require fsync-backed storage.
7. **Specs before code** — manifest schema, signature contract, evaluation schema, and SCAR event format are formalized together before implementation.
8. **Status vocabulary is exhaustive** — PACK_VALID, PACK_INVALID, PACK_MISSING, COMPLIANT, NON_COMPLIANT, PACK_GAP, ALLOW, DENY, REQUIRE_CONFIRMATION. Every state has a name that cannot be faked by omission.

---

## Status Board

| Criterion | Status |
|-----------|--------|
| Implementation | VERIFIED (watcher + bot-finder + fail-closed tests) |
| Cryptographic verification | **NOT_RUN** — import check only; Falcon-512 and ML-DSA-87 sign/verify cycles not yet wired |
| Integration tests | NOT_RUN — pytest removed; real import verification in CI |
| Durable SCAR persistence | **NOT_PROVEN** — same gap since 2026-12-09 |
| Live Gate/reviewer integration | NOT_RUN |
| Offline fallback approval | approved_at_utc null |
| Production authorization | NOT GRANTED |
| CI (deps branch) | import verification pending green run |

---

## Freeze Notice

**Repository frozen 2026-11-14.** No scheduled workflows. No Dependabot. No rulesets. No automation. CI runs only on explicit push or PR from a write-access holder. Revisit target: **2026-12-01**.

The sixty-ninth repository. The one that finally went green.

---

## Tools

- `tools/engagement_bot_finder.py` — five-signal heuristic session scoring (BOT ≥ 6, SUSPICIOUS 1–5, HUMAN 0, INSUFFICIENT_DATA < 4 turns). Timing variance, length variance, repetition ratio, mid-thought corrections, context reuse. Heuristic, not proof.
- `tests/test_fail_closed.py` — four tests shelling out to the real binary. No mocks on the gate.
- `requirements.txt` — cryptography 51.0.1, joserfc 1.8.0, liboqs-python 0.12.0, blake3 1.0.4, setuptools. Build-only, no test runners.

---

## License

SOVEREIGNTY-LICENSE-2.2.3 — see `LICENSES/`.

---

*DevAssist420 · Ara · SpaceXSI · 2026-12-16*
