---
phase: 03-upgrades-and-prestige
plan: 02
subsystem: game-loop
tags: [python, game-loop, save-load, upgrades, prestige, persistence]

# Dependency graph
requires:
  - phase: 03-upgrades-and-prestige
    plan: 01
    provides: UpgradeDef, UPGRADES, _recalculate_multipliers, prestige_reset, prestige_bonus, PRESTIGE_THRESHOLD, GameState Phase 3 fields

provides:
  - game.py upgrade purchase dispatch (z/x/c/v hotkeys) with already-owned and not-enough-points guards
  - game.py prestige hotkey ('p') checking total_earned >= PRESTIGE_THRESHOLD; triggers prestige_reset or "Need X" message
  - game.py SPACE click adds click_multiplier (not 1) to both points and total_earned
  - game.py tick gate tracks earned_this_tick in total_earned
  - save.py extended schema persisting prestige_count, upgrades_bought, total_earned
  - save.py backward-compatible load() with .get() defaults for Phase 3 fields
  - save.py _recalculate_multipliers called before _recalculate_pps in load()
  - PRESTIGE_HOTKEY='p' constant in state.py

affects:
  - 03-03 (renderer.py upgrade display reads upgrades_bought, click_multiplier, gen_multiplier from GameState)
  - 03-04 (prestige UI reads total_earned, prestige_count)

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "Upgrade dispatch loop in else-branch after generator loop — same guard pattern (break after match)"
    - "prestige elif branch before else-block — prestige takes priority over generator/upgrade dispatch"
    - "_recalculate_multipliers before _recalculate_pps in load() — gen_multiplier must be set before pps computed"
    - "total_earned tracked in both SPACE click branch and tick gate — cumulative across session"

key-files:
  created: []
  modified:
    - game.py
    - save.py
    - state.py

key-decisions:
  - "PRESTIGE_HOTKEY defined in state.py (not game.py) — consistent with module-level constants, importable by other modules"
  - "Upgrade loop placed after generator loop in else-branch — no hotkey conflicts, break prevents double-dispatch"
  - "format_number imported in game.py (not inline import) — cleaner, avoids local import in elif branch"
  - "_recalculate_multipliers must precede _recalculate_pps in load() — gen_multiplier must be current for pps formula (Pitfall 3 from RESEARCH.md)"

# Metrics
duration: 2min
completed: 2026-02-21
---

# Phase 3 Plan 02: Game Loop Wiring Summary

**Upgrade purchase dispatch and prestige hotkey wired into game.py; save.py extended with backward-compatible Phase 3 schema persisting prestige_count, upgrades_bought, total_earned**

## Performance

- **Duration:** ~2 min
- **Started:** 2026-02-21T10:52:34Z
- **Completed:** 2026-02-21T10:54:26Z
- **Tasks:** 2
- **Files modified:** 3 (game.py, save.py, state.py)

## Accomplishments

- Wired upgrade purchase handler into game.py `_handle_input` else-branch: iterates UPGRADES, checks already-owned/not-enough-points guards, calls `_recalculate_multipliers` then `_recalculate_pps` on purchase
- Added prestige `elif ch == PRESTIGE_HOTKEY` branch before the generator/upgrade else-block: checks `total_earned >= PRESTIGE_THRESHOLD`, triggers `prestige_reset` with bonus status message or shows "Need X more pts to prestige"
- Updated SPACE click branch: adds `click_multiplier` (not 1) to both `points` and `total_earned`
- Updated tick gate: extracts `earned_this_tick`, adds to both `points` and `total_earned`
- Added `PRESTIGE_HOTKEY = 'p'` to state.py for clean importability
- Extended save.py `save()` with `prestige_count`, `upgrades_bought`, `total_earned` fields
- Extended save.py `load()` to read Phase 3 fields with `.get()` defaults — Phase 2 saves load without error
- Added `_recalculate_multipliers(state)` call before `_recalculate_pps(state)` in `load()` per Pitfall 3 from RESEARCH.md
- All 67 tests pass, zero regressions

## Task Commits

1. **Task 1 — game.py + state.py** - `773b18f` (feat)
2. **Task 2 — save.py** - `6247922` (feat)

## Files Created/Modified

- `C:/dev/gsd/spaceinvader/game.py` - Upgrade dispatch loop, prestige elif branch, SPACE click_multiplier, tick gate total_earned tracking
- `C:/dev/gsd/spaceinvader/save.py` - Extended schema with Phase 3 fields; backward-compatible load(); _recalculate_multipliers before _recalculate_pps
- `C:/dev/gsd/spaceinvader/state.py` - Added PRESTIGE_HOTKEY='p' module-level constant

## Decisions Made

- `PRESTIGE_HOTKEY` defined in state.py so it can be imported by any module needing it (game.py, future test files)
- Upgrade loop placed in the `else` block after the generator loop — same pattern, no conflicts with z/x/c/v vs a/s/d
- `format_number` imported at top of game.py rather than inline in the `elif` branch — cleaner and consistent with project style
- `_recalculate_multipliers` precedes `_recalculate_pps` in `load()` — gen_multiplier must be computed from upgrades_bought before pps formula runs (Pitfall 3 from RESEARCH.md)

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None.

## Next Phase Readiness

- game.py now fully implements Phase 3 input handling: upgrade purchases (z/x/c/v), prestige ('p'), and total_earned tracking
- save.py is backward-compatible: Phase 2 saves load cleanly with prestige_count=0 and all upgrades_bought=False
- renderer.py (plan 03) can now display upgrade affordability, bought status, and prestige readiness using GameState fields that are properly maintained

---
*Phase: 03-upgrades-and-prestige*
*Completed: 2026-02-21*

## Self-Check: PASSED

- FOUND: game.py
- FOUND: save.py
- FOUND: state.py
- FOUND: .planning/phases/03-upgrades-and-prestige/03-02-SUMMARY.md
- FOUND commit: 773b18f (Task 1 — game.py upgrade handler, prestige hotkey, total_earned)
- FOUND commit: 6247922 (Task 2 — save.py Phase 3 schema extension)
