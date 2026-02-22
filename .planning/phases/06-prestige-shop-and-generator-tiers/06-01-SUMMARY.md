---
phase: 06-prestige-shop-and-generator-tiers
plan: "01"
subsystem: game-state
tags: [python, dataclass, tdd, prestige, generators, idle-game]

# Dependency graph
requires:
  - phase: 05-achievements
    provides: AchievementDef pattern, ACHIEVEMENTS before GameState ordering, achievements_unlocked field

provides:
  - PrestigeUpgradeDef frozen dataclass with id/name/hotkey/cost/description/kind/factor fields
  - PRESTIGE_SHOP tuple (Iron Will click x2, Streamlined gen x1.5, Experienced threshold x0.75)
  - GameState.pp_balance and GameState.prestige_shop_bought fields
  - Mine (e, 12000, 47.0) and Laboratory (f, 130000, 260.0) generators in GENERATORS (now 5 total)
  - GameState.owned default_factory as lambda: [0]*len(GENERATORS) (dynamic, not hardcoded)
  - prestige_reset awards +1 PP before zeroing run-state; pp_balance/prestige_shop_bought not zeroed
  - _recalculate_multipliers folds PRESTIGE_SHOP click/gen effects after UPGRADES loop
  - effective_prestige_threshold(state) -> int: returns 750_000 if Experienced is bought

affects:
  - 06-02-save (needs pp_balance + prestige_shop_bought + 5-element owned in save/load schema)
  - 06-03-game (needs PRESTIGE_SHOP dispatch, effective_prestige_threshold for prestige check)
  - 06-04-renderer (needs pp_balance row, 2 new generator rows, prestige shop section)

# Tech tracking
tech-stack:
  added: []
  patterns:
    - PrestigeUpgradeDef follows same frozen dataclass pattern as GeneratorDef/UpgradeDef/AchievementDef
    - PRESTIGE_SHOP and extended GENERATORS defined before GameState (default_factory constraint)
    - PP shop effects folded into _recalculate_multipliers (single source of truth, no double-application)
    - effective_prestige_threshold() as pure function — game.py uses it for prestige check, renderer for display

key-files:
  created:
    - tests/test_prestige_shop.py
  modified:
    - state.py
    - tests/test_generators.py
    - tests/test_upgrades.py

key-decisions:
  - "PrestigeUpgradeDef frozen dataclass follows AchievementDef pattern — id/name/hotkey/cost/description/kind/factor"
  - "PRESTIGE_SHOP hotkeys '1','2','3' — numeral keys not previously allocated, no conflicts"
  - "PP shop click/gen effects folded into _recalculate_multipliers (not a separate function) — single source of truth"
  - "pp_balance += 1 as FIRST line of prestige_reset — before zeroing, though formula is flat (+1) so ordering is academic"
  - "effective_prestige_threshold(state) pure function returns int — game.py and renderer.py both use it"
  - "GameState.owned: lambda: [0]*len(GENERATORS) — dynamic, fixed hardcoded [0,0,0] anti-pattern from RESEARCH.md Pitfall 1"

patterns-established:
  - "Phase 6 state pattern: GENERATORS/PRESTIGE_SHOP extended before GameState, default_factory uses len(COLLECTION)"
  - "PP economy: flat +1 PP per prestige, pp_balance/prestige_shop_bought never zeroed on reset"

requirements-completed:
  - PSHOP-01
  - PSHOP-02
  - GEN-04

# Metrics
duration: 3min
completed: 2026-02-21
---

# Phase 06 Plan 01: Phase 6 State Layer Summary

**PrestigeUpgradeDef + PRESTIGE_SHOP (3 PP upgrades) + Mine/Laboratory generators added to state.py via TDD, with dynamic owned list and PP economy foundation**

## Performance

- **Duration:** ~3 min
- **Started:** 2026-02-21T15:49:25Z
- **Completed:** 2026-02-21T15:51:58Z
- **Tasks:** 2 (RED + GREEN TDD cycle)
- **Files modified:** 4

## Accomplishments

- TDD RED: 24-test suite in tests/test_prestige_shop.py covering PrestigeUpgradeDef, GameState PP fields, prestige_reset PP award, _recalculate_multipliers shop effects, effective_prestige_threshold, and new generators — all failing before implementation
- TDD GREEN: state.py extended with all Phase 6 data structures and functions — all 43 target tests pass, all 116 total tests pass
- Fixed RESEARCH.md Pitfall 1 anti-pattern: GameState.owned default_factory changed from hardcoded [0,0,0] to lambda: [0]*len(GENERATORS)

## Task Commits

Each task was committed atomically:

1. **Task 1: RED — failing tests** - `96aa3fa` (test)
2. **Task 2: GREEN — implement state.py** - `8939688` (feat)

_TDD plan: test commit then implementation commit_

## Files Created/Modified

- `tests/test_prestige_shop.py` - Full TDD suite: TestPrestigeUpgradeDef, TestGameStatePhase6Fields, TestPrestigeReset, TestRecalculateMultipliers, TestEffectivePrestigeThreshold, TestNewGenerators (24 tests)
- `state.py` - PrestigeUpgradeDef dataclass, PRESTIGE_SHOP tuple (3 entries), Mine+Laboratory in GENERATORS, dynamic owned default_factory, pp_balance + prestige_shop_bought in GameState, extended _recalculate_multipliers, modified prestige_reset, new effective_prestige_threshold function
- `tests/test_generators.py` - Updated: len(GENERATORS)==5, hotkeys a/s/d/e/f, owned defaults to 5 zeros
- `tests/test_upgrades.py` - Fixed regression: test_prestige_reset_zeroes_owned updated for 5-generator owned list

## Decisions Made

- PP shop effects folded into existing `_recalculate_multipliers` (not a new function) — avoids double-application, single source of truth
- `pp_balance += 1` as first line of `prestige_reset` — PP is permanent, not zeroed; flat +1 per prestige formula
- `effective_prestige_threshold` as a pure function (not inline in game.py) — reusable by both game.py and renderer.py
- `GameState.owned` default_factory fixed to `lambda: [0] * len(GENERATORS)` — resolves Pitfall 1 from RESEARCH.md

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Fixed test_upgrades.py regression from GENERATORS expansion**
- **Found during:** Task 2 (GREEN — implement state.py), post-GREEN full test suite run
- **Issue:** `test_prestige_reset_zeroes_owned` in test_upgrades.py expected `[0, 0, 0]` but `prestige_reset` now resets to `[0]*len(GENERATORS)` = 5 zeros after adding Mine + Laboratory
- **Fix:** Updated test to use `s.owned = [3, 2, 1, 0, 0]` and assert `[0] * len(GENERATORS)` — test now correctly reflects 5-generator world
- **Files modified:** `tests/test_upgrades.py`
- **Verification:** `python -m unittest discover tests` — 116 tests, all pass
- **Committed in:** `8939688` (Task 2 GREEN commit)

---

**Total deviations:** 1 auto-fixed (Rule 1 - Bug)
**Impact on plan:** Necessary correctness fix — test_upgrades.py was correct for 3 generators but broke when GENERATORS grew to 5. No scope creep.

## Issues Encountered

None beyond the expected test_upgrades.py regression from GENERATORS expansion.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- state.py foundation is complete and fully tested (116 tests pass)
- 06-02 (save/load) can now extend save schema for pp_balance, prestige_shop_bought, and 5-element owned list
- 06-03 (game loop) can add PRESTIGE_SHOP hotkey dispatch and effective_prestige_threshold for prestige check
- 06-04 (renderer) can add PP balance row, 2 new generator rows, and prestige shop section

---
*Phase: 06-prestige-shop-and-generator-tiers*
*Completed: 2026-02-21*
