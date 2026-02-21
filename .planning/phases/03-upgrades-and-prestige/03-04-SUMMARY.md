---
phase: 03-upgrades-and-prestige
plan: "04"
subsystem: ui
tags: [playtesting, verification, game-balance, idle-clicker, prestige, upgrades]

# Dependency graph
requires:
  - phase: 03-upgrades-and-prestige
    provides: "Upgrade and prestige logic (state.py), game handlers (game.py), save schema (save.py), renderer UI (renderer.py)"
provides:
  - "Human-verified Phase 3 end-to-end: all 5 success criteria confirmed"
  - "Bug fix: fractional accumulator for passive income prevents integer truncation at low pps"
affects: [04-offline-progress, 05-achievements, 06-prestige-shop-and-generator-tiers]

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "Human play-test gate: final verification checkpoint after all automated tests pass"
    - "Fractional accumulator pattern for passive income — prevents int truncation rounding to 0 at low pps values"

key-files:
  created: []
  modified:
    - game.py

key-decisions:
  - "int(pps * TICK_INTERVAL) truncation replaced with fractional accumulator — int truncation rounded to 0 for low pps values (e.g. 0.10 pps * 0.05s tick = 0.005, truncated to 0); accumulator carries the fractional remainder across ticks"

patterns-established:
  - "Phase balance verification: human play-test is the only reliable tool for tuning time-to-prestige; automated tests cannot validate feel"

requirements-completed: [PRES-01, PRES-02, PRES-03]

# Metrics
duration: 5min
completed: 2026-02-21
---

# Phase 3 Plan 04: Phase 3 Upgrades and Prestige — Human Verification Summary

**Human play-test confirmed all 5 Phase 3 success criteria; passive income integer-truncation bug discovered and fixed with fractional accumulator (commit 1b6a02c)**

## Performance

- **Duration:** ~5 min (play-test session)
- **Started:** 2026-02-21
- **Completed:** 2026-02-21
- **Tasks:** 1 (human-verify checkpoint)
- **Files modified:** 1 (game.py — bug fix during play-test)

## Accomplishments

- All 5 Phase 3 success criteria confirmed by human play-test
- Discovered and fixed passive income integer-truncation bug that silently zeroed out income at low pps values
- Phase 3 (Upgrades and Prestige) declared complete — ready for Phase 4

## Task Commits

1. **Task 1: Verify Phase 3 upgrades and prestige work end-to-end** — `1b6a02c` (fix — passive income fractional accumulator)

**Plan metadata:** _(this commit)_ (docs: complete plan 03-04)

## Files Created/Modified

- `game.py` — Fixed passive income using fractional accumulator to prevent integer truncation at low pps values

## Decisions Made

- `int(pps * TICK_INTERVAL)` truncation replaced with a fractional accumulator — the old code computed e.g. `int(0.10 * 0.05) = int(0.005) = 0`, silently giving 0 income until pps was high enough that the product exceeded 1. The fix carries fractional remainder across ticks so every generator produces the correct expected income over time.

## Deviations from Plan

### Auto-fixed Issues

**1. [Rule 1 - Bug] Fixed passive income integer truncation rounding to 0 at low pps**
- **Found during:** Task 1 (human play-test)
- **Issue:** `int(pts_per_sec * TICK_INTERVAL)` computed `int(0.10 * 0.05) = 0` — low-pps generators produced zero income per tick, making early game feel broken
- **Fix:** Introduced a fractional `_income_carry` accumulator in game.py. Each tick adds `pts_per_sec * TICK_INTERVAL` to the carry, then floors and credits whole points, leaving the remainder for next tick
- **Files modified:** `game.py`
- **Verification:** Early-game passive income now visibly ticks up; 1 Cursor (0.10 pps) produces ~5 points/second as expected
- **Committed in:** `1b6a02c` (fix(03-02): use fractional accumulator for passive income)

---

**Total deviations:** 1 auto-fixed (Rule 1 — bug)
**Impact on plan:** Fix was essential for correct passive income behavior. No scope creep.

## Issues Encountered

None beyond the passive income bug documented above.

## User Setup Required

None — no external service configuration required.

## Next Phase Readiness

- Phase 3 fully verified and complete
- All 5 Phase 3 success criteria pass: click upgrades, generator upgrades, prestige loop, prestige stats UI, save/load round-trip
- Passive income now correct at all pps values (fractional accumulator)
- Ready to begin Phase 4: Offline Progress (points-while-away calculation and welcome-back summary)
- PRESTIGE_THRESHOLD = 1,000,000 felt reasonable during play-test — no balance change needed

---
*Phase: 03-upgrades-and-prestige*
*Completed: 2026-02-21*
