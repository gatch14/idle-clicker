---
phase: 06-prestige-shop-and-generator-tiers
plan: "03"
subsystem: game-loop
tags: [python, input-handling, prestige, idle-game, hotkeys]

# Dependency graph
requires:
  - phase: 06-prestige-shop-and-generator-tiers
    plan: "01"
    provides: PRESTIGE_SHOP tuple, effective_prestige_threshold function, pp_balance/prestige_shop_bought fields in GameState

provides:
  - game.py prestige shop hotkey dispatch for '1'/'2'/'3' with afford/owned/insufficient guards
  - game.py prestige handler using effective_prestige_threshold(state) — Experienced item reduces threshold dynamically
  - Prestige status message includes '+1 PP' notification
  - _recalculate_multipliers called after prestige_reset to re-apply shop effects on new run
  - Mine ('e') and Laboratory ('f') handled automatically by existing generator loop

affects:
  - 06-04-renderer (display prestige shop section, effective threshold, PP balance)

# Tech tracking
tech-stack:
  added: []
  patterns:
    - Prestige shop dispatch follows same pattern as upgrade dispatch — enumerate(PRESTIGE_SHOP) with hotkey match, afford/owned/insufficient guards, break after match
    - effective_prestige_threshold(state) used at hotkey-press time — dynamic threshold computed on demand
    - _recalculate_multipliers + _recalculate_pps called after prestige_reset — ensures shop effects re-applied before pts_per_sec recomputed

key-files:
  created: []
  modified:
    - game.py

key-decisions:
  - "PRESTIGE_THRESHOLD removed from game.py import — effective_prestige_threshold replaces all raw threshold comparisons"
  - "_recalculate_multipliers called after prestige_reset in game.py — shop effects (which survive reset) must be re-applied to restored state"
  - "Prestige status message updated to include '+1 PP' — player feedback for PP economy"
  - "No additional generator hotkey code needed — GENERATORS tuple extended in 06-01, existing loop handles all 5 generators"

patterns-established:
  - "Prestige shop dispatch: enumerate(PRESTIGE_SHOP) with pshop.hotkey match — consistent with UPGRADES dispatch pattern"
  - "Post-prestige recalc order: prestige_reset -> _recalculate_multipliers -> _recalculate_pps — multipliers must precede pps formula"

requirements-completed:
  - PSHOP-01
  - PSHOP-02
  - GEN-04

# Metrics
duration: 1min
completed: 2026-02-22
---

# Phase 06 Plan 03: Game Loop Wiring Summary

**Prestige shop dispatch ('1'/'2'/'3' hotkeys) and effective_prestige_threshold integration wired into game.py — PP economy fully playable**

## Performance

- **Duration:** ~1 min
- **Started:** 2026-02-22T10:35:32Z
- **Completed:** 2026-02-22T10:36:51Z
- **Tasks:** 1
- **Files modified:** 1

## Accomplishments

- Updated game.py import to remove PRESTIGE_THRESHOLD and add PRESTIGE_SHOP + effective_prestige_threshold
- Prestige hotkey handler now uses effective_prestige_threshold(state) — Experienced shop item reduces prestige cost dynamically
- Prestige success message now includes '+1 PP' to inform player of PP award
- _recalculate_multipliers called after prestige_reset to re-apply shop effects that survive the reset
- Prestige shop dispatch loop added: '1'/'2'/'3' keys buy shop items with already-owned, insufficient-PP, and success paths
- Mine ('e') and Laboratory ('f') work automatically via the existing generator hotkey dispatch loop — no extra code needed

## Task Commits

Each task was committed atomically:

1. **Task 1: Update game.py imports, prestige handler, and add shop dispatch** - `2f4c21f` (feat)

## Files Created/Modified

- `game.py` - Updated import (PRESTIGE_THRESHOLD removed, PRESTIGE_SHOP + effective_prestige_threshold added); prestige handler updated; prestige shop dispatch loop added (14 new lines)

## Decisions Made

- PRESTIGE_THRESHOLD removed from game.py entirely — effective_prestige_threshold(state) is the single source of truth for threshold computation, usable by both game.py and renderer.py
- _recalculate_multipliers called after prestige_reset before _recalculate_pps — multipliers must be current before pps formula uses gen_multiplier
- No new generator code needed — the existing `for i, gen in enumerate(GENERATORS)` loop automatically handles the 2 new generators added in 06-01

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- game.py is complete for Phase 6 — all hotkeys, prestige shop, and effective threshold wired
- 06-04 (renderer) can now add PP balance row, new generator rows, and prestige shop section to the display
- All 116 tests pass with the new game.py

## Self-Check: PASSED

- game.py: FOUND
- 06-03-SUMMARY.md: FOUND
- Commit 2f4c21f: FOUND

---
*Phase: 06-prestige-shop-and-generator-tiers*
*Completed: 2026-02-22*
