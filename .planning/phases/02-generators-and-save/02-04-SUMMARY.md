---
phase: 02-generators-and-save
plan: "04"
subsystem: game-loop
tags: [python, idle-clicker, generators, save-load, passive-income, atexit, signal]

# Dependency graph
requires:
  - phase: 02-01
    provides: GameState, GENERATORS, generator_cost, _recalculate_pps, GeneratorDef
  - phase: 02-02
    provides: save(), load() — atomic JSON persistence with os.replace()
  - phase: 02-03
    provides: renderer.render() with generator shop, affordability highlight, status line
provides:
  - Fully functional game loop wiring all Phase 2 subsystems together
  - Generator purchase via a/s/d hotkeys with affordability check
  - Passive income tick (20 Hz) incrementing points by int(pts_per_sec * TICK_INTERVAL)
  - Status message (Not enough points) with 20-tick auto-clear timer
  - save-on-exit via _cleanup() called by atexit + SIGINT + try/finally
  - load-on-start via state = load() in main()
affects: [03-prestige, 04-polish]

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "_cleanup() as first-call save: save(state) before renderer.cleanup() — terminal alive during write"
    - "STATUS_DURATION = 20 ticks (1 second at 20 Hz) for status message lifetime"
    - "int() truncation on passive income: int(pts_per_sec * TICK_INTERVAL) preserves points-as-int invariant"
    - "Generator dispatch in else-branch — no conflict with SPACE/Q hotkeys"

key-files:
  created: []
  modified:
    - game.py

key-decisions:
  - "save(state) is FIRST call in _cleanup() — before renderer.cleanup() and kb._restore() so terminal is alive during write"
  - "STATUS_DURATION = 20 ticks = 1 second at 20 Hz — brief enough not to annoy, long enough to read"
  - "int(pts_per_sec * TICK_INTERVAL) preserves points-as-int invariant established in Phase 1"
  - "Generator hotkeys dispatched in else-branch — no conflict with SPACE/Q; break after match prevents double-dispatch"
  - "save() NOT called inside _game_loop — only on exit via _cleanup() per RESEARCH.md anti-patterns"

patterns-established:
  - "Triple cleanup: atexit + SIGINT + try/finally — all exit paths covered (Q, Ctrl+C, uncaught exception)"
  - "Input drained before tick gate — SPACE clicks register on every loop iteration, not just render ticks (Phase 1 pattern maintained)"

requirements-completed: [GEN-02, GEN-03, SAVE-01, SAVE-02]

# Metrics
duration: 2min
completed: 2026-02-21
---

# Phase 2 Plan 04: Wire Phase 2 Game Loop Summary

**Generator purchase (a/s/d hotkeys), passive income at 20 Hz, status timer, and atomic save/load integrated into game.py to complete the idle clicker game loop**

## Performance

- **Duration:** 2 min
- **Started:** 2026-02-21T06:04:52Z
- **Completed:** 2026-02-21T06:06:06Z
- **Tasks:** 1
- **Files modified:** 1

## Accomplishments

- Replaced Phase 1 skeleton game.py with fully functional Phase 2 implementation
- Generator hotkey dispatch (a/s/d) triggers purchase if affordable, or sets "Not enough points" status msg with 20-tick auto-clear
- Passive income tick: state.points += int(state.pts_per_sec * TICK_INTERVAL) runs at 20 Hz
- load() called in main() — prior session restored on launch (SAVE-02)
- save(state) called as first step in _cleanup() — progress persisted on Q and Ctrl+C (SAVE-01)
- All 15 Phase 2 tests pass with no regressions

## Task Commits

Each task was committed atomically:

1. **Task 1: Extend game.py with purchase handler, passive income tick, save/load, and status timer** - `69be78c` (feat)

**Plan metadata:** (docs commit — see below)

## Files Created/Modified

- `game.py` - Phase 2 full game loop: generator purchase, passive income, save/load, status timer

## Decisions Made

- save(state) is FIRST call in _cleanup() before renderer.cleanup() — terminal is alive during write, avoids race on some terminals
- STATUS_DURATION = 20 ticks = 1 second at 20 Hz — concise enough not to annoy while still readable
- int(pts_per_sec * TICK_INTERVAL) preserves the points-as-int invariant established in Phase 1 (no float accumulation)
- Generator hotkey dispatch in else-branch so SPACE/Q take priority; break after match prevents double-dispatch
- save() NOT called inside _game_loop — only on exit per RESEARCH.md (avoids disk I/O every tick)

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- Complete idle clicker MVP is working: click for points, buy generators, earn passive income, progress persists
- Phase 3 (Prestige) can build on this foundation — all state fields (points, owned, pts_per_sec) are stable
- Blocker noted: prestige game balance (time-to-prestige target 5-10 min) requires playtesting

---
*Phase: 02-generators-and-save*
*Completed: 2026-02-21*
