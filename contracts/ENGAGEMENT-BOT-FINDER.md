# Engagement Bot Finder

**Contract ID:** SOVEREIGNTY-ONE:CONTRACT:ENGAGEMENT-BOT-FINDER:v1.0

## Purpose

Heuristic bot-like vs human-like session scoring. Five independent signals. BOT requires 6+ points; one signal alone is SUSPICIOUS. Fewer than four turns returns INSUFFICIENT_DATA.

This is a **heuristic, not proof** of identity or automation. Timing and language patterns can produce false positives. Callers must not use this result as the sole basis for enforcement, rewards, or account decisions.

## Signals

| Signal | Points | Threshold | Meaning |
|--------|--------|-----------|--------|
| Timing variance | 2 | CV < 0.25 | Metronomic gaps |
| Length variance | 2 | CV < 0.30 | Uniform response lengths |
| Repetition ratio | 2 | > 0.30 exact dupes, or 2+ near-dupes (Jaccard > 0.85) | Copy-paste behavior |
| Mid-thought corrections | 1 | Zero hits across 5+ turns | No self-interruption — too clean |
| Context reuse | 2 | 2+ user turns echo assistant tokens at > 60% | Scripted callback |

## Classification

- 6+ points: **BOT**
- 1-5 points: **SUSPICIOUS**
- 0 points: **HUMAN**
- < 4 turns: **INSUFFICIENT_DATA**

## Implementation

See `tools/engagement_bot_finder.py`.

## Invariant

A bot-finder score is **input to judgment**, never an automatic enforcement trigger. The Heavy Judge Gate evaluates it; the human decides.
