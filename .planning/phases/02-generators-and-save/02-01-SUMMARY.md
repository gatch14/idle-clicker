---
phase: 02-generators-and-save
plan: "01"
subsystem: testing
tags: [python, unittest, dataclass, tdd]

# Dependency graph
requires:
  - phase: 01-core-loop
    provides: GameState dataclass, state.py base structure
provides:
  - GeneratorDef frozen dataclass with name/hotkey/base_cost/pps fields
  - GENERATORS tuple (Cursor/Granny/Factory) as module-level constant
  - generator_cost(gen, owned) -> int using 1.15^n formula
  - _recalculate_pps(state) summing gen.pps * owned for all generators
  - GameState.owned (list of 3 ints, default_factory), status_msg, status_timer fields
  - tests/test_generators.py with 15 TDD tests (TestGeneratorCost, TestGameStateDefaults, TestRecalculatePps)
affects:
  - 02-02 (shop/purchase logic uses GENERATORS, generator_cost, GameState.owned)
  - 02-03 (save/load needs GameState.owned, status_msg, status_timer)
  - 02-04 (renderer shop display uses GENERATORS, generator_cost)

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "TDD with stdlib unittest: RED commit then GREEN commit for pure-function logic"
    - "frozen dataclass for immutable game config data (GeneratorDef)"
    - "default_factory=lambda: [...] for mutable list defaults in dataclasses"

key-files:
  created:
    - tests/test_generators.py
  modified:
    - state.py

key-decisions:
  - "GeneratorDef is a frozen dataclass — immutable config, safe to use as dict key if needed"
  - "GROWTH_RATE = 1.15 as module-level constant — single source of truth for cost scaling"
  - "int() truncation (not round()) for generator_cost — matches plan spec: int(10 * 1.15^1) = 11 not 12"

patterns-established:
  - "Generator definitions live in state.py as module-level GENERATORS tuple — imported by all other modules"
  - "Pure functions (generator_cost, _recalculate_pps) defined at module level, not as methods"

requirements-completed: [GEN-01]

# Metrics
duration: 2min
completed: 2026-02-21
---

# Phase 2 Plan 01: Generator Data Model + TDD Summary

**GeneratorDef frozen dataclass, GENERATORS tuple (Cursor/Granny/Factory), generator_cost() with 1.15^n formula, and _recalculate_pps() verified with 15 TDD tests**

## Performance

- **Duration:** ~2 min
- **Started:** 2026-02-21T05:57:31Z
- **Completed:** 2026-02-21T05:58:41Z
- **Tasks:** 1 (TDD: RED + GREEN commits)
- **Files modified:** 2

## Accomplishments
- Created tests/test_generators.py with 15 tests covering generator_cost, GameState defaults, and _recalculate_pps
- Extended state.py with GeneratorDef frozen dataclass, GENERATORS tuple (Cursor/Granny/Factory), generator_cost(), _recalculate_pps()
- Extended GameState with owned (list, default_factory), status_msg, status_timer
- All 15 tests pass; game.py still imports and launches without errors

## Task Commits

Each task was committed atomically:

1. **Task 1 RED: add failing tests for generator_cost()** - `87e6f6f` (test)
2. **Task 1 GREEN: extend state.py with generator data model** - `0df9dfe` (feat)

_Note: TDD task split into test commit then implementation commit_

## Files Created/Modified
- `tests/test_generators.py` - 15 TDD tests: TestGeneratorCost, TestGameStateDefaults, TestRecalculatePps
- `state.py` - Extended with GeneratorDef, GENERATORS, generator_cost, _recalculate_pps, and 3 new GameState fields

## Decisions Made
- GeneratorDef is a frozen dataclass — immutable config data, hashable if needed
- GROWTH_RATE = 1.15 as named module constant — single source of truth
- int() truncation (not round()) per spec: int(10 * 1.15^1) = int(11.5) = 11

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness
- Generator data model complete and TDD-verified; all Phase 2 plans can now import GENERATORS, generator_cost, _recalculate_pps from state.py
- GameState.owned, status_msg, status_timer ready for purchase/shop/save logic in 02-02 through 02-04

---
*Phase: 02-generators-and-save*
*Completed: 2026-02-21*

## Self-Check: PASSED

- FOUND: tests/test_generators.py
- FOUND: state.py
- FOUND: .planning/phases/02-generators-and-save/02-01-SUMMARY.md
- FOUND commit: 87e6f6f (RED phase)
- FOUND commit: 0df9dfe (GREEN phase)
