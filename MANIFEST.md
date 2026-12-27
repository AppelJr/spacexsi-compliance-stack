# SpaceXSI Compliance Stack — Baseline Manifest

**Status:** BASELINE SEALED
**Date:** 2026-11-14
**Owner:** Appel420 / Derek Appel
**Contract:** SOVEREIGNTY-ONE:CONTRACT:SPACEXSI-COMPLIANCE-STACK:v1.0

## Purpose

This repository is the single source of truth for the SpaceXSI compliance posture. Every rule SpaceXSI imposes maps to an existing component or names a gap. Anything that does not map does not ship.

## Overachievement Bar

Compliance that merely satisfies a requirement is the floor. Overachievement means every rule gets:

- an **enforcement mechanism**
- an **audit trail** (SCAR)
- a **failure mode that fails closed**

before anyone has to ask.

Silent degradation is not a bug. It is a liability event.

## Rule-to-Component Map

| Rule | Component | Enforcement | SCAR Event | Failure Mode |
|------|-----------|------------|------------|-------------|
| Fail-closed SCAR recording | AI Model Watcher (`_record`) | Blocks routing on `False` | `MODEL_SELECTED` / `MODEL_SELECTION_BLOCKED` | Return `None`, no route |
| No fabricated timestamps | Offline Fallback Policy | `approved_at_utc` must be RFC 3339; `None` = DENY | Fallback activation row | DENY |
| DevAssist420 is judge, not voter | Heavy Judge Gate | Relay-only; no ballot | Judge relay rows | N/A — structural |
| Jurisdiction packs required | Rule-Pack Loader | Missing pack = no compliance | Pack load/fail rows | Fail-closed |
| Durable persistence | DurableSCARLedger | fsync + flock + symlink rejection | Append rows | Refuse advance |
| Rule eval ≠ authorization | Authorization Gate | Independent identity + capability + policy check | Allow/Deny/RequireConfirmation rows | Block |
| No user surveillance | Watcher scope | Assistant-side only | Scope invariant rows | N/A — structural |
| No blind GitHub actions | Tulip card gate | Pros/cons + explicit accept before any repo write | Tulip decision rows | Refuse action |
| No auto-push of skills | Skill system only | Skills live in Grok skill system | N/A | N/A |
| No silent uploads | Upload gate | Every upload logged | Upload rows | Block |
| No cloud dependency where on-device possible | Runtime modes LOCAL/HYBRID/ONLINE | LOCAL default; networked modes need explicit owner auth | Mode change rows | DENY |
| No sandbox | Runtime posture | N/A | N/A | N/A |
| No credentials in SCAR | SCAR payload filter | Strip before append | N/A | Refuse |
| No React, no Vercel, no mocks | Stack invariants | Detector + CI | N/A | CI fail |
| Exact model identity | Watcher `_is_exactly_available` | No fuzzy matching | Resolution rows | Block |
| N/A-only = PACK_GAP | Evaluation Engine | Never silent pass | PACK_GAP rows | Flag |
| Quarantine ≠ permanent rejection | Quarantine module | Containment + evidence only | Quarantine rows | Release path required |
| Signature verification | Rule-Pack Loader | `signed_by` vs independent CA key | Pack validation rows | PACK_INVALID |
| Canonical serialization | Rule-Pack Loader | Defined before SHA3-512 | N/A | PACK_INVALID |
| Rollback protection | Rule-Pack Loader | Reject older valid-signed packs | N/A | PACK_INVALID |
| Freshness | Rule-Pack Loader | Version + parent hash + activation + revocation | N/A | PACK_INVALID |
| Jurisdiction ≠ claimed location | Jurisdiction Lens | Independent source required | N/A | PACK_MISSING |
| Evidence per rule | Evaluation Engine | rule_id + version + result + evidence ref + timestamp | Per-rule rows | PACK_GAP |

## Architecture Placement

```
HUMAN OWNER
    |
DEVASSIST420 / ENVELOPE (relay, not voter)
    |
SCAR CORE CHAIN
    Integrity, provenance, ledger tip
    |
RULE-PACK MODULE
    Signature, digest, jurisdiction, version
    |
RULE EVALUATION ENGINE
    PASS / FAIL / N/A
    |
INDEPENDENT AUTHORIZATION GATE
    Identity + capabilities + policy + approvals
    |
ALLOW / DENY / REQUIRE_CONFIRMATION
```

## Architecture Decision

The Rule-Pack Module is a **policy-evaluation subsystem**, not an authority subsystem. It can establish compliance eligibility and trigger quarantine, but it cannot grant permissions.

## Specification Review Status

- Implementation: NOT_VERIFIED
- Cryptographic verification: NOT_RUN
- Integration tests: NOT_RUN
- Production authorization: NOT_APPROVED
- Durable persistence: NOT_PROVEN (restart test pending)

## Next Steps

1. Restart test: record MODEL_SELECTED, kill process, confirm row survives.
2. Formalize manifest schema, signature-verification contract, evaluation result schema, SCAR event format.
3. Wire watcher to DurableSCARLedger.append_event via explicit adapter.
4. Add integration, failure-injection, and review-of-review tests.
5. Report actual test results and changed-file evidence.
