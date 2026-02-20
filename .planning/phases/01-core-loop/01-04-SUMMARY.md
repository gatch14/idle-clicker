---
phase: 01-core-loop
plan: "04"
subsystem: game-loop
tags: [python, game-loop, input-handling, signal, atexit, terminal, integration, stdlib]

# Dependency graph
requires:
  - "utils.py: format_number()"
  - "state.py: GameState dataclass"
  - "input.py: KBHit non-blocking keyboard reader"
  - "renderer.py: setup() / render() / cleanup()"
provides:
  - "game.py: main() — full runnable entry point for Phase 1 idle clicker"
  - "game.py: _game_loop() — 20 Hz fixed-tick loop (input → tick gate → render)"
  - "game.py: _handle_input() — drains all keypresses, SPACE increments points, Q sets running=False"
  - "game.py: triple cleanup registration — atexit + SIGINT + try/finally"
affects: [02-generators, 03-upgrades, 04-prestige]

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "Fixed-tick loop at 20 Hz (TICK_INTERVAL = 0.05s) via time.perf_counter() — CPU-idle between ticks"
    - "Input drained before tick gate — SPACE clicks registered on every iteration, not just render ticks"
    - "_cleanup() defined once, registered in atexit + SIGINT handler + try/finally — single source of truth"
    - "signal.signal(SIGINT) → _cleanup() + sys.exit(0) → atexit fires (harmless duplicate, idempotent)"
    - "time.sleep(max(0.0, remaining)) — prevents negative sleep, compensates for tick overshoot"

key-files:
  created:
    - game.py
  modified: []

key-decisions:
  - "Input drained before tick gate — SPACE clicks registered immediately even between render ticks, per spec ('immediately sees point total increase')"
  - "Triple cleanup registration (atexit + SIGINT + try/finally) — covers all exit paths: normal Q exit, Ctrl+C, uncaught exception"
  - "No print() in game.py — all output through renderer.py (consistent with renderer pattern from Plan 03)"

patterns-established:
  - "game.py is the sole entry point — all modules wired here, none call each other directly"
  - "Phase 1 complete: utils → state → input → renderer → game all integrated, fully playable"

requirements-completed: [CORE-01, CORE-02, CORE-03, CORE-04, CORE-05]

# Metrics
duration: 5min
completed: 2026-02-20
---

# Phase 1 Plan 04: game.py Entry Point and End-to-End Verification Summary

**Fixed-tick 20 Hz game loop in game.py integrating all four Phase 1 modules — human-verified working: SPACE increments, K/M/B/T formats, no-flicker render, Q and Ctrl+C both exit cleanly**

## Performance

- **Duration:** 5 min
- **Started:** 2026-02-20T15:33:00Z
- **Completed:** 2026-02-20T15:39:00Z
- **Tasks:** 2 (1 auto + 1 human-verify checkpoint)
- **Files modified:** 1

## Accomplishments

- `game.py` created as the sole entry point — wires utils, state, input, and renderer into a working game
- Fixed-tick loop at 20 Hz: input drained every iteration, render only on tick boundary (50 ms)
- Triple cleanup guarantee: atexit + SIGINT handler + try/finally — terminal always restored regardless of exit path
- Human-verified all 9 Phase 1 success criteria: alternate screen, centered display, SPACE increments, K/M/B/T at 1000+, auto-refresh, no flicker, Q exits clean, Ctrl+C exits clean
- Phase 1 (Core Loop) fully complete — all 4 plans executed and verified

## Task Commits

1. **Task 1: game.py — entry point and fixed-tick game loop** - `fbcb3e8` (feat)
2. **Task 2: Verify complete Phase 1 game works end-to-end** - human-verify checkpoint, approved by user

**Plan metadata:** (docs commit below)

## Files Created/Modified

- `game.py` — 50 lines, stdlib only (sys, os, time, atexit, signal); imports state, input, renderer; runs as `python game.py`

## Decisions Made

- Input is drained before the tick gate so SPACE clicks are registered on every loop iteration — not just during render ticks. This produces the "immediate" counter update feel specified in requirements.
- `_cleanup()` is defined once and registered three ways (atexit, SIGINT, try/finally). This avoids duplicate teardown code and ensures idempotency — renderer.cleanup() is safe to call twice.
- No `print()` in game.py — all output routed through renderer.py, consistent with the "all terminal I/O flows through renderer.py" pattern established in Plan 03.

## Deviations from Plan

None — plan executed exactly as written. game.py is a direct implementation of the plan's specified code, and the human-verify checkpoint passed on first attempt with all 9 criteria confirmed.

## Issues Encountered

None.

## User Setup Required

None — no external service configuration required. The game runs with:
```
python game.py
```
No pip installs. No environment variables. Stdlib only.

## Next Phase Readiness

- Phase 1 complete. All five modules (utils.py, state.py, input.py, renderer.py, game.py) implemented and human-verified.
- Phase 2 (generators) can proceed: game.py game loop already has a placeholder comment for the generator tick (`# Phase 1: no generator tick`), ready to be expanded.
- GameState.pts_per_sec is already defined in state.py and already rendered — Phase 2 only needs to populate it.
- Entry point (game.py), render loop, and input handling are stable — Phase 2 only extends state and adds tick logic.

## Self-Check: PASSED

- FOUND: game.py
- FOUND: .planning/phases/01-core-loop/01-04-SUMMARY.md
- FOUND commit: fbcb3e8 (feat(01-04): implement game.py fixed-tick game loop entry point)

---
*Phase: 01-core-loop*
*Completed: 2026-02-20*
