---
phase: 05-achievements
plan: "01"
subsystem: state
tags: [python, dataclasses, achievements, tdd, unittest]

# Dependency graph
requires:
  - phase: 03-upgrades-and-prestige
    provides: GameState with upgrades_bought/prestige_count/total_earned fields, UPGRADES tuple pattern
provides:
  - AchievementDef frozen dataclass in state.py
  - ACHIEVEMENTS tuple of 7 entries with lambda predicates
  - GameState.achievements_unlocked list field (default [False]*7)
  - test_achievements.py with 21 predicate coverage tests
affects:
  - 05-achievements plan 02 (game loop wiring)
  - 05-achievements plan 03 (save schema extension)
  - 05-achievements plan 04 (renderer extension)

# Tech tracking
tech-stack:
  added: [typing.Callable (stdlib)]
  patterns:
    - frozen dataclass with field(compare=False, hash=False) for non-hashable fields
    - module-level tuple constant defined before GameState (ordering constraint pattern)
    - lambda predicates in frozen dataclass for testable conditions without DSL

key-files:
  created: [tests/test_achievements.py]
  modified: [state.py]

key-decisions:
  - "AchievementDef uses field(compare=False, hash=False) on condition — callable excluded from __eq__/__hash__ to avoid unhashable type errors on frozen dataclass"
  - "ACHIEVEMENTS defined before GameState (same ordering requirement as UPGRADES) — GameState.achievements_unlocked default_factory needs len(ACHIEVEMENTS) at class-definition time"
  - "Lambda predicate bodies evaluated lazily — lambdas referencing GameState fields defined before GameState class are safe because GameState exists by first call time"
  - "7 achievements chosen: first_click, first_generator, ten_generators, first_upgrade, first_prestige, earn_1k, earn_1m — covers all main game milestones"
  - "Callable predicates chosen over string DSL or enum — directly testable in isolation, co-located with definition, no parser needed"

patterns-established:
  - "AchievementDef pattern: frozen dataclass with callable predicate field excluded from comparison/hashing"
  - "Pre-GameState ordering: static catalog constants (GENERATORS, UPGRADES, ACHIEVEMENTS) all defined before GameState"

requirements-completed: [RETN-02]

# Metrics
duration: 2min
completed: 2026-02-21
---

# Phase 5 Plan 01: AchievementDef + ACHIEVEMENTS + GameState Extension Summary

**AchievementDef frozen dataclass with 7 lambda-predicate achievements and GameState.achievements_unlocked list field, validated via TDD with 21 unittest tests**

## Performance

- **Duration:** 2 min
- **Started:** 2026-02-21T15:11:37Z
- **Completed:** 2026-02-21T15:13:10Z
- **Tasks:** 2 (RED + GREEN; REFACTOR skipped — no cleanup needed)
- **Files modified:** 2

## Accomplishments

- AchievementDef frozen dataclass defined in state.py with `field(compare=False, hash=False)` on condition to handle non-hashable callables
- ACHIEVEMENTS tuple of 7 entries placed before GameState with correct ordering (prerequisite for default_factory)
- GameState.achievements_unlocked field defaults to `[False] * len(ACHIEVEMENTS)` via lambda default_factory
- 21-test suite covers AchievementDef frozen behavior, all 7 predicate boundary conditions, and GameState defaults
- Full test suite passes with 0 regressions (88 total tests)

## Task Commits

Each task committed atomically:

1. **RED: Write failing achievement tests** - `4e4fb79` (test)
2. **GREEN: Implement AchievementDef, ACHIEVEMENTS, GameState field** - `e64ccdd` (feat)

**Plan metadata:** (docs commit — see below)

_Note: TDD plan — RED commit intentionally fails, GREEN commit passes all tests_

## Files Created/Modified

- `C:/dev/gsd/spaceinvader/tests/test_achievements.py` - 21-test TDD suite covering all 7 achievement predicates, AchievementDef frozen behavior, GameState.achievements_unlocked defaults
- `C:/dev/gsd/spaceinvader/state.py` - Added `from typing import Callable`, AchievementDef dataclass, ACHIEVEMENTS tuple (7 entries), GameState.achievements_unlocked field

## Decisions Made

- `field(compare=False, hash=False)` on condition field: frozen dataclasses auto-generate `__eq__` and `__hash__` from all fields; callables are not predictably hashable, so excluding condition prevents errors
- ACHIEVEMENTS ordered before GameState: same constraint as UPGRADES — default_factory lambda captures the name `ACHIEVEMENTS` at class-definition time, so the name must resolve then
- Lambda predicates evaluated lazily: body not executed at definition time, so lambdas defined before GameState class safely reference GameState fields when called
- REFACTOR phase skipped: code was already clean and consistent with GeneratorDef/UpgradeDef patterns — no cleanup required

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None — ordering constraint (AchievementDef + ACHIEVEMENTS before GameState) was correctly anticipated in the plan and research. No NameError or circular dependency issues encountered.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- state.py provides the complete static achievement catalog ready for game loop wiring (plan 02)
- ACHIEVEMENTS tuple is append-safe — future achievements can be added at the end without breaking existing save files
- Predicate tests validate the contract between the catalog and GameState fields
- Ready for: plan 02 (game.py `_check_achievements` function + tick gate wiring)

---
*Phase: 05-achievements*
*Completed: 2026-02-21*
