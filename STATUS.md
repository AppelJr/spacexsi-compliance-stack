# Verification Status Board

| Criterion | Status |
|-----------|--------|
| Implementation | VERIFIED (watcher + bot-finder + fail-closed tests) |
| Cryptographic verification | NOT_RUN |
| Integration tests | PARTIAL (4 fail-closed tests passing in CI, no mocks) |
| Production authorization | NOT_APPROVED |
| Durable SCAR persistence | NOT_PROVEN (restart test pending) |
| Offline fallback approval | PENDING (approved_at_utc = null) |
| CI on main | GREEN (5/5 runs passing) |
| CI on spacexsi/ara | GREEN (1/1 run passing) |
| RustPython sync PR | MERGED (705 commits absorbed) |
| SOVEREIGNTY-LICENSE-2.2.2 | MERGED (LICENSES copy + detector rendering) |
| spacexsi-compliance-stack seed | COMPLETE |

## What Green CI Proves

Automated checks passed against the real binary with zero mocks. It does **not** prove durable persistence, cryptographic verification, or live Gate/reviewer integration.

## What This Repo Proves

The rules exist in one place, mapped to components, with enforcement and failure modes named. Four schemas formalized before implementation. Five contracts sealed. One heuristic bot-finder that self-labels as heuristic. That is the baseline. Everything above the baseline line is unproven until tested.
