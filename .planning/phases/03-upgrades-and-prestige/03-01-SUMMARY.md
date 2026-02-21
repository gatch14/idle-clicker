---
phase: 03-upgrades-and-prestige
plan: 01
subsystem: testing
tags: [python, unittest, tdd, dataclass, state-machine]

# Dependency graph
requires:
  - phase: 02-generators-and-save
    provides: GameState, GENERATORS, _recalculate_pps, GeneratorDef — extended by this plan

provides:
  - UpgradeDef frozen dataclass with name/hotkey/cost/kind/factor fields
  - UPGRADES tuple (4 entries: 2 click, 2 gen) with zxcv hotkeys
  - PRESTIGE_THRESHOLD=1_000_000 and PRESTIGE_MULTIPLIER=1.5 constants
  - GameState Phase 3 fields: upgrades_bought, click_multiplier, gen_multiplier, prestige_count, total_earned
  - _recalculate_multipliers: multiplicative stacking for click and gen upgrade kinds
  - Updated _recalculate_pps: applies gen_multiplier * PRESTIGE_MULTIPLIER^prestige_count
  - prestige_bonus(n): returns PRESTIGE_MULTIPLIER ** n
  - prestige_reset: increments prestige_count, zeros run-state, calls _recalculate_pps
  - tests/test_upgrades.py: 45 test cases (TDD test suite for all Phase 3 state logic)

affects:
  - 03-02 (game.py upgrade purchase logic depends on UPGRADES, _recalculate_multipliers)
  - 03-03 (renderer.py upgrade display depends on UPGRADES, GameState fields)
  - 03-04 (prestige UI depends on prestige_reset, prestige_bonus, PRESTIGE_THRESHOLD)

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "TDD RED-GREEN-REFACTOR: failing tests committed before implementation"
    - "Multiplicative stacking: upgrade factors multiplied together (not summed)"
    - "Prestige bonus applied in _recalculate_pps only — avoids double-application"
    - "UPGRADES defined before GameState — required for len(UPGRADES) in default_factory"

key-files:
  created:
    - tests/test_upgrades.py
  modified:
    - state.py

key-decisions:
  - "UpgradeDef is a frozen dataclass — immutable config, consistent with GeneratorDef pattern"
  - "Hotkeys z/x/c/v chosen — no conflicts with generators (a/s/d) or game keys (q/space)"
  - "click_multiplier stored as int via int() cast — always a power of 2, matches plan spec"
  - "Prestige bonus applied in _recalculate_pps only (not _recalculate_multipliers) — avoids double-application (Pitfall 4 from RESEARCH.md)"
  - "prestige_reset calls _recalculate_pps at end — ensures pts_per_sec is consistent on return even though result is 0.0 with no generators"
  - "UPGRADES defined before GameState at module level — required since GameState.upgrades_bought default_factory references len(UPGRADES)"

patterns-established:
  - "Pure functions on GameState: _recalculate_multipliers, _recalculate_pps, prestige_reset, prestige_bonus take state as argument, return None (mutate in place)"
  - "Multiplicative stacking: iterate zip(UPGRADES, state.upgrades_bought), multiply running product for each bought upgrade"

requirements-completed: [UPG-01, UPG-02, PRES-01, PRES-02]

# Metrics
duration: 2min
completed: 2026-02-21
---

# Phase 3 Plan 01: Upgrades and Prestige State Layer Summary

**UpgradeDef/UPGRADES dataclass + GameState Phase 3 fields + multiplicative multiplier math + prestige reset logic — all validated by 45 TDD tests with zero regressions across 67 total tests**

## Performance

- **Duration:** ~2 min
- **Started:** 2026-02-21T10:47:30Z
- **Completed:** 2026-02-21T10:49:20Z
- **Tasks:** 3 (RED, GREEN, REFACTOR)
- **Files modified:** 2

## Accomplishments

- Wrote 45 test cases covering UpgradeDef structure, GameState defaults, _recalculate_multipliers (7 cases), _recalculate_pps with multiplier and prestige (5 cases), prestige_bonus (3 cases), prestige_reset (12 cases), and constants (2 cases)
- Extended state.py with UpgradeDef frozen dataclass, UPGRADES tuple (4 entries), PRESTIGE_THRESHOLD/PRESTIGE_MULTIPLIER constants, 5 new GameState fields, _recalculate_multipliers, updated _recalculate_pps, prestige_bonus, and prestige_reset
- Zero regressions: all 22 existing tests continue to pass (test_generators.py + test_utils.py)

## Task Commits

Each TDD phase was committed atomically:

1. **RED — Failing tests** - `e8dd6cd` (test)
2. **GREEN — State.py implementation** - `def7744` (feat)
3. **REFACTOR** — No changes required; code was clean on first pass

**Plan metadata:** (docs commit below)

_Note: TDD plan — three commits: test (RED), feat (GREEN), no refactor needed_

## Files Created/Modified

- `C:/dev/gsd/spaceinvader/tests/test_upgrades.py` - 45 TDD test cases for all Phase 3 state logic (TestUpgradeDef, TestGameStateDefaults, TestRecalculateMultipliers, TestRecalculatePps, TestPrestigeBonus, TestPrestige, TestConstants)
- `C:/dev/gsd/spaceinvader/state.py` - Extended with UpgradeDef, UPGRADES, PRESTIGE_THRESHOLD, PRESTIGE_MULTIPLIER, Phase 3 GameState fields, _recalculate_multipliers, updated _recalculate_pps, prestige_bonus, prestige_reset

## Decisions Made

- UpgradeDef uses `frozen=True` — consistent with GeneratorDef pattern, prevents accidental mutation of config
- Hotkeys z/x/c/v avoid all conflicts with game keys (q/space) and generator keys (a/s/d)
- click_multiplier stored as `int(click_mult)` — always a power of 2, avoids storing 2.0 as float
- Prestige bonus applied in `_recalculate_pps` only, not `_recalculate_multipliers` — prevents double-application (Pitfall 4 from RESEARCH.md)
- `prestige_reset` calls `_recalculate_pps` at the end even though result is 0.0 — ensures pts_per_sec is always consistent and future-proof if logic changes
- UPGRADES tuple defined before GameState class — required since `default_factory=lambda: [False] * len(UPGRADES)` needs UPGRADES at class definition time

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- state.py now provides the complete Phase 3 state foundation: all data types, constants, multiplier math, and prestige logic are tested and correct
- game.py (plan 02) can import and use: UPGRADES, _recalculate_multipliers, prestige_reset, PRESTIGE_THRESHOLD, GameState.upgrades_bought/click_multiplier/total_earned
- renderer.py (plan 03) can import and use: UPGRADES, GameState.upgrades_bought/click_multiplier/gen_multiplier
- Prestige game balance (time-to-prestige at ~5-10 min) still requires playtesting — constants cannot be tuned without running the game

---
*Phase: 03-upgrades-and-prestige*
*Completed: 2026-02-21*

## Self-Check: PASSED

- FOUND: tests/test_upgrades.py
- FOUND: state.py
- FOUND: .planning/phases/03-upgrades-and-prestige/03-01-SUMMARY.md
- FOUND commit: e8dd6cd (RED — failing tests)
- FOUND commit: def7744 (GREEN — implementation)
