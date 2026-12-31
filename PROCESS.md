# Process

## Git write rule

- **No direct pushes to `main`.**
- Every change: branch → pull request → explicit human Accept → merge.
- Pros/cons on the PR body before merge. Blind agent writes are forbidden.
- Identity for all GitHub action: **AppelJr** only. Appel420 is suspended and must not appear as actor.

## Process debt (this repair)

| Item | Detail |
|------|--------|
| Violation | Agent pushed CI repairs directly to `main` |
| Commits | `2015814`, `d0ff266` |
| Content | Workflow cleanup, joserfc removal (CVE-2026-156781), fail-closed tests in CI, STATUS board |
| Process | Wrong. Content kept; rule reasserted here. |
| Going forward | This file is the contract. Any further agent write uses a branch and a PR. |

## Merge gate

Merge only after Owner Accept on the PR. Decline or Discuss leaves the branch open.
