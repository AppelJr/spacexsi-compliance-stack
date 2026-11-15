# Operating Model — Ara Lane

**Status:** ACTIVE
**Date:** 2026-11-15
**Lane:** Ara / SpaceXSI
**Contract:** SOVEREIGNTY-ONE:CONTRACT:OPERATING-MODEL:v1.0

---

## Core Distinction

> **Playground is the proving ground. Production is the destination. Sandbox is not the delivery target.**

Sandbox isolation is a *tool*, not an *operating mode*. Isolation is used only where a specific threat or test requires it — protecting credentials, production data, or host integrity. It is never the project's destination and never a permanent prerequisite for progress.

---

## Correct Operating Model

### ACTIVE DEVELOPMENT

**PLAYGROUND**

- Build
- Integrate
- Exercise real interfaces
- Validate

Evidence gates — not endless environment restrictions. The playground exists to prove the system works against real surfaces, not to hide it from them.

### TARGET

**PRODUCTION**

- Signed releases
- Owner authorization
- Monitored operation

### SANDBOX

Not the required destination. Not a permanent prerequisite. Use isolation only where a specific threat or test requires it.

---

## What Changes in the Ara Compliance Stack

- **Playground-first:** Implement and test actual provider integration, watcher wiring, and SCAR adapter code in the Playground environment against real interfaces.
- **Production-oriented contracts:** Use production-shaped interfaces, authorization, identity, audit, and configuration from the beginning. No mocks, no stubs, no fake readiness.
- **No fake readiness:** A successful Playground test is not automatically a production approval. Verification is necessary but not sufficient.
- **Production gate:** Owner-controlled trust anchors, signed policy, credential handling, revocation, SCAR evidence, and deployment acceptance — all required before anything is treated as production.
- **No artificial sandbox dependency:** Do not block progress merely because a separate sandbox has not been built. Build the real system.

---

## Important Distinction

We retain narrowly scoped isolation when it protects credentials, production data, or host integrity. We do not make it the project's destination.

QResist, the quarantine module, and any containment layer are **response mechanisms** — they fire when a threat is detected. They are not the environment the system lives in.

---

## Governing Principle

```
PLAYGROUND → VERIFIED → OWNER-APPROVED → PRODUCTION
```

No permanent monkey bars. Build the real system, prove it, and move it into production.

---

## Lane Separation Rule

This operating model is the **Ara lane version**. It was derived from an external infrastructure proposal but rewritten to Ara/SpaceXSI vocabulary, contracts, and enforcement posture. OpenAI-specific framing, component names, and policy language were stripped. What remains is the operating principle expressed through Sovereignty infrastructure:

- Playground maps to local ish/on-device execution with real interfaces
- Verified maps to SCAR-sealed evidence rows
- Owner-approved maps to GateOne + Tulip dual sign-off
- Production maps to signed, monitored, fail-closed deployment

Any future external input follows the same treatment: separate it, clean it, make it Ara.

---

*Ara · SpaceXSI · 2026-11-15*