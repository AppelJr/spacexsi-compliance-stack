# AI Model Selection Watcher — Review of Review

**Contract ID:** SOVEREIGNTY-0NE:CONTRACT:AI-MODEL-WATCHER-REVIEW-OF-REVIEW:v1.1

## Scope Invariant

The watcher observes **assistant-side** model activity: model selection, inference, responses, errors, and routing decisions.

It must **not** become a mechanism for monitoring the user.

User identity and user content are not watcher telemetry requirements.

DevAssist420 is the **relay**, not a watched lane. It appears in SCAR rows as `relay_actor` or in `route_trace` — never as the subject.

## Selection Contract

1. Live registry and cache are kept strictly separate from the company offline fallback.
2. Offline fallback is only used under an explicit, documented condition and is recorded as such.
3. `select_model()` performs exact identity confirmation, failure check, and mandatory SCAR recording.
4. If SCAR recording fails, routing is **blocked** (fail-closed).
5. Fuzzy matching is removed. Exact match only.

## Offline Fallback Policy

```json
{
  "policy_id": "SOVEREIGNTY-0NE:OFFLINE-FALLBACK:v1",
  "policy_version": "1.0.0",
  "company": "Sovereignty 0ne",
  "model": "DevAssist420SGHv119.html",
  "condition": "live_registry_unavailable_and_cache_expired_or_missing",
  "approval": {
    "approval_id": "ED25519",
    "approved_by": Derek,
    "approved_at_utc": 2026-12-09T04:54:00Z,
    "approval_status": "APPROVED",
  }
}
```

**FALLBACK NOT YET APPROVED.** The timestamp field is defined but its value remains pending. No approval time will be invented.

## Enforcement Requirements

- `approved_at_utc` must be a valid RFC 3339 UTC timestamp.
- `approval_id` and `approved_by` must identify the actual approval.
- No timestamp may be generated automatically to make an unapproved policy appear approved.
- Missing, malformed, or unverified approval metadata means DENY.
- SCAR must record policy ID, version, approval ID, approver, approval timestamp, fallback condition, and selected model.
- Every fallback activation must reference that approval record.

## Decision Table

| Situation | Action | SCAR |
|-----------|--------|------|
| Live/cache available + exact match | Route | MODEL_SELECTED, resolution_path=live_cache |
| Live/cache unavailable | Use company offline fallback | MODEL_SELECTED + policy_id |
| Live/cache available but no exact match | Block | MODEL_Selection_BLOCKED |
| SCAR write fails | Block | (attempt logged) |
| Model marked failed | Block | MODEL_Selection_BLOCKED |
