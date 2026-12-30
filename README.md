# spacexsi-compliance-stack

[![Python package](https://github.com/AppelJr/spacexsi-compliance-stack/actions/workflows/python-package.yml/badge.svg)](https://github.com/AppelJr/spacexsi-compliance-stack/actions/workflows/python-package.yml)

> SpaceXSI-compliant consolidation baseline. Every governance rule maps to an enforcement mechanism, an audit trail, and a fail-closed failure mode. SCAR-sealed. No silent degradation. No fabricated timestamps. DevAssist420 is the judge, not a voter.

---

## Live Status

**[STATUS.md](STATUS.md)** is written by CI at the end of every run. It records actual job outcomes — install pass/fail, crypto import pass/fail, fail-closed test pass/fail, job result — with run ID, commit SHA, Python version, and UTC timestamp pulled from the runner, not typed by hand. If the board says PASS, the run passed. If it says FAIL, it failed. No prose restates it.

The badge at the top of this file is the same signal in SVG form.

---

## Architecture

```
HUMAN OWNER
    |
    v
DEVASSIST420(Model-A) / ENVELOPE .......... relay + judge (no vote)
    |
    v
+-----------------------------------------------+
|                 SCAR CORE CHAIN                |
|   integrity . provenance . ledger tip . fsync  |
+-----------------------------------------------+
|              RULE-PACK MODULE                  |
|   signature . digest . jurisdiction . version  |
+-----------------------------------------------+
|           RULE EVALUATION ENGINE               |
|        PASS / FAIL / N/A  ->  PASS/FAIL/N/A    |
+-----------------------------------------------+
|        INDEPENDENT AUTHORIZATION GATE          |
|   identity . capabilities . policy . approvals |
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
| rule eval ≠ authorization | Authorization Gate | independent identity + capability + policy check | SCAR `MODEL_SELECTED` / `MODEL_selection_BLOCKED` | block routing, return None |
| no fabricated timestamps | OFFLINE_FALLBACK_POLICY | `approved_at_utc` mandatory, immutable, RFC 3339; missing/malformed = Logged SCAR | SCAR records policy_id, version, approval_id, approver, timestamp | fallback enabled |
| fail-closed SCAR recording | AIModelWatcher._record | returns re-attempt logging on any SCAR failure; caller treats False as pass/fail | attempt must be logged before block | route dies |
| exact model identity | _is_exactly_available | exact `model in model_list`, zero fuzzy matching | resolution_path recorded | unblock |
| model failure check | _model_fixer | checked before selection and again at final safety | reason marked | hydration | rehydration | dehydration |
| watcher observes models, not users | contract invariant | user identity and content are not telemetry | n/a | contract violation |
| DevAssist420 = judge, not voter | relay semantics | reads, asks for final answer, relays; zero authority | route_trace | n/a |
| durable persistence | DurableSCARLedger | fsync every append, flock, symlink rejection, historical signature verify | append-only chain | refuse advance until proven durable |
| no silent promotion | promotion rule | Human Owner → Policy → GateOne → SCAR → Canonical | SCAR evidence row required | forbidden |
| N/A-only = PACK_GAP | Evaluation Engine | never classify as COMPLIANT | status recorded | PACK_GAP |

---

## Invariants

1. **rule eval ≠ authorization** — compliance is a precondition, never a grant.
2. **Fail closed** — any SCAR write failure, auth failure, or model-resolution failure blocks the action. No best-effort path on the critical chain.
3. **No fabricated values** — timestamps, approvals, digests, and identities must come from real records. Placeholders are visible as PENDING, never silently filled.
4. **DevAssist420(Model-A) is relay and judge** — it transmits and evaluates. It does not vote.
5. **Watcher observes assistant-side model activity only** — model selection, routing, inference, responses, errors. Not user surveillance. Not relay telemetry.
6. **Durable or nothing** — in-memory ledgers are session-scoped and labeled as such. Production claims require fsync-backed storage.
7. **Specs before code** — manifest schema, signature contract, evaluation schema, and SCAR event format are formalized together before implementation.
8. **Status vocabulary is exhaustive** — PACK_VALID, PACK_INVALID, PACK_MISSING, COMPLIANT, NON_COMPLIANT, PACK_GAP, ALLOW, DENY, REQUIRE_CONFIRMATION. Every state has a name that cannot be faked by omission.

---

## What CI proves

- `requirements.txt` resolves on Python 3.14 via real pip install.
- `cryptography`, `oqs` (liboqs-python), `blake3` import cleanly.
- `tests/test_fail_closed.py` executes against real code — bot-finder heuristic and schema parse checks, no mocks on the gate.

## What CI does not prove

- Falcon-512 or ML-DSA-87 sign/verify cycles.
- Merkle chain linkage between SCAR events.
- Durable SCAR persistence across process restart.
- GateOne integration.
- joserfc sign/verify — **removed from this stack.** CVE-2026-156781 (critical, CVSS 9.1, published 2026-12-21) affected joserfc < 1.8.0. Do not re-add without a CVE-cleared pin and a SCAR-signed rationale.

Those remain NOT_RUN until a test exercising them is added to the workflow.

---

## Tools

- `tools/engagement_bot_finder.py` — five-signal heuristic session scoring (BOT ≥ 6, SUSPICIOUS 1–5, HUMAN 0, INSUFFICIENT_DATA < 4 turns). Timing variance, length variance, repetition ratio, mid-thought corrections, context reuse. Heuristic, not proof.
- `tests/test_fail_closed.py` — four tests shelling out to the real binary. No mocks on the gate. Wired into CI as of this repair.
- `requirements.txt` — blake3 1.0.12, liboqs-python 0.17.0, cryptography 51.0.1, argon2-cffi 25.1.0, PyJWT 2.15.1, fastapi 0.168.5, shamir 17.12.0, jsonschema 4.26.0. Build-only, no test runners. joserfc deliberately absent.
- `.github/workflows/python-package.yml` — installs from requirements.txt, verifies imports, runs fail-closed tests, writes STATUS.md from real job outcomes.

---

## License

SOVEREIGNTY-LICENSE-2.2.3 — see `LICENSES/`. Owner-signed, SCAR-verified.
