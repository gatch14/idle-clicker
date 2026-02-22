---
phase: 06-prestige-shop-and-generator-tiers
plan: "02"
subsystem: persistence
tags: [python, json, save-load, backward-compat, idle-game]

# Dependency graph
requires:
  - phase: 06-prestige-shop-and-generator-tiers/06-01
    provides: pp_balance + prestige_shop_bought fields in GameState, PRESTIGE_SHOP tuple, 5-element GENERATORS

provides:
  - save.py persists pp_balance and prestige_shop_bought to savegame.json
  - load() reads both fields with .get() defaults (backward compat with pre-Phase-6 saves)
  - PRESTIGE_SHOP imported in save.py for backward-compat slice-pad pattern
  - 5-element owned list correctly handled via existing [0]*n default path

affects:
  - 06-03-game (game loop reads pp_balance for prestige shop dispatch, now persisted across sessions)
  - 06-04-renderer (renderer reads pp_balance for display, now persisted across sessions)

# Tech tracking
tech-stack:
  added: []
  patterns:
    - backward-compat slice-pad: (raw + [False]*n)[:n] — same pattern as achievements_unlocked, now applied to prestige_shop_bought
    - pp_balance/prestige_shop_bought are permanent meta-currency: NOT in "Derived fields NOT saved" comment block

key-files:
  created: []
  modified:
    - save.py

key-decisions:
  - "PRESTIGE_SHOP added to save.py imports — needed for n_pshop = len(PRESTIGE_SHOP) in backward-compat load"
  - "prestige_shop_bought uses same slice-pad pattern as achievements_unlocked — (raw_pshop + [False]*n_pshop)[:n_pshop]"
  - "pp_balance and prestige_shop_bought placed after achievements_unlocked in save() dict and docstring — consistent ordering with state.py field order"
  - "5-element owned backward-compat already correct: [0]*n default path pads short saves without code change"

patterns-established:
  - "Backward-compat list field: (raw_list + [default]*n)[:n] — established in Phase 5 for achievements, reapplied for prestige_shop_bought"
  - "Phase 6 save fields: pp_balance (int, default 0) and prestige_shop_bought (bool list, default all-False) are permanent meta-currency, always saved"

requirements-completed:
  - PSHOP-03
  - GEN-05

# Metrics
duration: 2min
completed: 2026-02-22
---

# Phase 06 Plan 02: Save/Load Extension for Phase 6 Fields Summary

**save.py extended to persist pp_balance and prestige_shop_bought using the established backward-compat slice-pad pattern, round-trip verified with all 116 tests passing**

## Performance

- **Duration:** ~2 min
- **Started:** 2026-02-22T10:35:30Z
- **Completed:** 2026-02-22T10:37:03Z
- **Tasks:** 1
- **Files modified:** 1

## Accomplishments

- save() now writes pp_balance and prestige_shop_bought to savegame.json as permanent meta-currency fields
- load() reads both fields with .get() defaults — old saves (no pp_balance key) load as pp_balance=0, prestige_shop_bought=[False,False,False]
- 5-element owned list backward-compat verified: existing [0]*n default path pads old 3-entry saves correctly, no code change needed
- Module docstring updated to list two new persisted fields
- Recalculate call order confirmed correct: _recalculate_multipliers -> _recalculate_pps -> _sync_achievements

## Task Commits

Each task was committed atomically:

1. **Task 1: Extend save() and load() for Phase 6 fields** - `0ddfb51` (feat)

## Files Created/Modified

- `save.py` - Import PRESTIGE_SHOP; save() adds pp_balance + prestige_shop_bought; load() backward-compat reads both fields; updated docstring

## Decisions Made

- PRESTIGE_SHOP imported in save.py solely for `n_pshop = len(PRESTIGE_SHOP)` — needed for the slice-pad default pattern in load()
- prestige_shop_bought uses the exact same slice-pad pattern as achievements_unlocked — consistent, proven approach
- pp_balance and prestige_shop_bought deliberately NOT listed in "Derived fields intentionally NOT saved" — they ARE saved (permanent meta-currency)
- 5-element owned backward-compat required no code change — existing `[int(x) for x in data.get('owned', [0]*n)][:n]` already handles short lists

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- save.py foundation is complete: all Phase 6 state fields persist across sessions
- 06-03 (game loop) can add PRESTIGE_SHOP hotkey dispatch — pp_balance will survive exit/relaunch
- 06-04 (renderer) can display pp_balance row — balance reflects actual persisted value

---
*Phase: 06-prestige-shop-and-generator-tiers*
*Completed: 2026-02-22*

## Self-Check: PASSED

- FOUND: save.py
- FOUND: .planning/phases/06-prestige-shop-and-generator-tiers/06-02-SUMMARY.md
- FOUND: commit 0ddfb51 (feat(06-02): extend save/load for Phase 6 pp_balance and prestige_shop_bought)
