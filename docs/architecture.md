# Architecture

## Layers

1. **Human Owner** — the only decision-maker.
2. **DevAssist420 / Envelope** — relay and Heavy Judge. Reads, asks, relays. No vote.
3. **SCAR Core Chain** — sha3-512 hash-chained ledger. Integrity and provenance. Append-only.
4. **Rule-Pack Module** — signature, digest, jurisdiction, version. Policy evaluation, not authority.
5. **Rule Evaluation Engine** — PASS / FAIL / N/A per rule per sub-record.
6. **Independent Authorization Gate** — identity + capabilities + policy + approvals. ALLOW / DENY / REQUIRE_CONFIRMATION.

## Runtime Modes

| Mode | Behavior |
|------|----------|
| LOCAL (default) | Loopback-only. No external or LAN requests. |
| HYBRID | Loopback plus explicitly authorized hosts. |
| ONLINE | Remote traffic only when explicitly enabled by deployment policy. |

## Canonical Runtime Map

```
DevAssist420SGHv119.html
  -> START_SERVER.sh
      -> static dashboard :9898
      -> python3_bridge.py :9897
      -> server.js         :9899
  -> frontend/runtime/transport.js
  -> frontend/runtime/hawking-channel.js
  -> frontend/runtime/sg-hawking-integration.js
  -> frontend/runtime/sghv119-bootstrap.js
  -> integration/repository-registry.json
```

`config/runtime-coherence.json` is the source of truth for dashboard, launcher, bridge paths, ports, aliases, and legacy/separate-runtime classification.

## Status Reporting

Status endpoints must report UNAVAILABLE, DENY, or REQUIRE_APPROVAL rather than claiming an unavailable capability is active.
