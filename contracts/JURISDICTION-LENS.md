# Per-Device Jurisdiction Lens

**Contract ID:** SOVEREIGNTY-ONE:CONTRACT:JURISDICTION-LENS:v1.0

## Purpose

A per-device jurisdiction lens sits on top of the SCAR chain and decides what any given device is allowed to do based on where it is and what rules it loaded.

## Invariants

- rule pack ≠ chain integrity
- rule eval ≠ authorization
- jurisdiction lens ≠ identity
- missing pack ≠ silent pass

## Flow

```
ANY DEVICE (phone / IoT / desktop)
    | boots
    v
SCAR CORE CHAIN (sha3-512 ledger, sub-records)
    | ledger tip
    v
RULE-PACK LOADER
    pack_id | version | jurisdiction | hash
    verifies digest vs SCAR, sealed manifest
    |
    +-- valid --> JURISDICTION PACK ATTACHED
    |                |
    |                | each rule checked
    |                v
    |         RULE EVALUATION ENGINE
    |         For each sub-record: For each rule in pack: PASS | FAIL | N/A
    |         ALL-PASS -> COMPLIANCE ELIGIBLE
    |         ANY-FAIL -> QUARANTINE (fail + rule_id, SCAR-logged)
    |         N/A-only -> PACK_GAP flagged (never compliance)
    |                |
    |                v
    |         AUTHORIZATION GATE (independent)
    |         Identity + device trust + capability scope + owner approval + policy
    |         ALLOW -> AUTHORIZED (SCAR-logged: speak/show/save/copy/files)
    |         DENY -> BLOCKED
    |
    +-- invalid/missing --> FAIL-CLOSED: no pack = no compliance
```

## Security Boundaries

| Component | Responsibility | Must not imply |
|-----------|---------------|----------------|
| SCAR Core Chain | Ledger integrity and provenance | Compliance |
| Rule-Pack Loader | Manifest and digest verification | Trust in signer by itself |
| Jurisdiction Lens | Select applicable jurisdictional rules | Device identity |
| Evaluation Engine | PASS / FAIL / N/A | Authorization |
| Quarantine | Containment and evidence preservation | Permanent rejection |
| Authorization Gate | Independent permission decision | Automatic approval from compliance |

## Mandatory Controls Before Implementation

1. **Signature verification:** Verify signed_by against an independently trusted owner/CA key.
2. **Canonical serialization:** Define exactly how the rules blob is serialized before SHA3-512 hashing.
3. **Rollback protection:** Reject unauthorized older pack versions, even if signatures remain valid.
4. **Freshness:** Verify pack version, parent hash, activation state, and revocation info.
5. **Jurisdiction selection:** Do not infer jurisdiction solely from a device's claimed location.
6. **N/A handling:** N/A-only results produce PACK_GAP, never compliance.
7. **Evidence:** Record each rule's ID, version, evaluation result, evidence reference, and timestamp in SCAR.

## Revised Decision Statuses

| Status | Meaning |
|--------|--------|
| PACK_VALID | Manifest and signature verified |
| PACK_INVALID | Digest, signature, or structure invalid |
| PACK_MISSING | No applicable pack |
| COMPLIANT | All applicable rules passed |
| NON_COMPLIANT | At least one applicable rule failed |
| PACK_GAP | No applicable rule produced a meaningful result |
| ALLOW | Independent authorization granted |
| DENY | Independent authorization refused |
| REQUIRE_CONFIRMATION | Human approval required |
