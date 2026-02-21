---
phase: 03-upgrades-and-prestige
plan: 03
subsystem: ui
tags: [python, ansi, terminal, renderer, upgrades, prestige]

# Dependency graph
requires:
  - phase: 03-01
    provides: UPGRADES tuple, prestige_bonus(), PRESTIGE_THRESHOLD — all consumed by renderer
  - phase: 02-03
    provides: BOLD/DIM/RESET ANSI constants, _build_frame pattern, _format_gen_row convention

provides:
  - renderer._build_frame with prestige stats row (count + bonus multiplier) always visible
  - 4-row upgrade section with BOLD/DIM affordability styling; bought upgrades show [OWNED]
  - Always-visible prestige trigger row [P] with BOLD when total_earned >= PRESTIGE_THRESHOLD
  - Stable frame height regardless of upgrade purchase state (28 lines constant)
  - Footer with upgrade hotkey hints ([Z]/[X]/[C]/[V]) alongside generator and game controls

affects: [03-02, 03-04, game_loop]

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "Bought upgrades show [OWNED] in DIM (not hidden) — required for stable frame height"
    - "prestige_bonus() called inline in _build_frame for stats display"
    - "Upgrade rows use same BOLD/DIM/RESET affordability pattern as generator rows"

key-files:
  created: []
  modified:
    - renderer.py

key-decisions:
  - "Upgrade rows never hidden — [OWNED] placeholder maintains constant line count (Pitfall 5 pattern from RESEARCH.md)"
  - "upg_rows built via zip(UPGRADES, state.upgrades_bought) — consistent with gen_rows pattern"
  - "Footer includes [P] Prestige alongside generator and upgrade hotkeys for full discoverability"

patterns-established:
  - "Frame height stability: always render N rows for N upgrades — bought shows [OWNED], not removed"
  - "Section ordering: stats -> generators -> upgrades -> prestige trigger -> status -> footer"

requirements-completed: [PRES-03, UPG-01, UPG-02]

# Metrics
duration: 3min
completed: 2026-02-21
---

# Phase 3 Plan 03: Upgrades and Prestige UI Summary

**renderer.py extended with always-visible prestige stats row, 4-row upgrade section with BOLD/DIM affordability, and [P] prestige trigger — frame height stable at 28 lines before and after upgrade purchases**

## Performance

- **Duration:** ~3 min
- **Started:** 2026-02-21T10:52:40Z
- **Completed:** 2026-02-21T10:55:30Z
- **Tasks:** 1 completed
- **Files modified:** 1

## Accomplishments

- Import line updated to pull UPGRADES, PRESTIGE_THRESHOLD, prestige_bonus from state
- Prestige stats line added to stats block showing count and multiplier (x1.00 at prestige_count=0)
- 4-row upgrade section rendered with BOLD for affordable, DIM for unaffordable; bought = DIM [OWNED]
- Always-visible prestige trigger row [P] with BOLD when total_earned >= PRESTIGE_THRESHOLD
- Footer extended with upgrade hotkey hints alongside existing generator and game controls
- Frame line count verified stable at 28 lines in both fresh and post-purchase states
- All 67 existing tests continue to pass (zero regressions)

## Task Commits

Each task was committed atomically:

1. **Task 1: Extend renderer.py with prestige stats, upgrade section, and prestige trigger row** - `7fb3c5e` (feat)

## Files Created/Modified

- `renderer.py` - Extended _build_frame with prestige stats row, 4-row upgrade section, prestige trigger row, and updated footer

## Decisions Made

- Upgrade rows are never hidden when bought — show [OWNED] in DIM style. This maintains constant frame height (avoids Pitfall 5 from RESEARCH.md: layout jump on purchase).
- Section ordering follows visual hierarchy: stats -> generators -> upgrades -> prestige trigger -> status -> footer. Prestige trigger is grouped with upgrades section not with the stats block, so it reads as an action available in the shop, not a passive status.
- Footer includes [P] Prestige hint explicitly (even though the prestige row already shows it) for footer completeness alongside generator and upgrade hotkeys.

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness

- renderer.py now exposes the full upgrade and prestige UI; Plan 02 (game loop wiring) can dispatch upgrade hotkeys (z/x/c/v) and prestige hotkey (p) and the renderer will immediately reflect state changes
- Plan 04 (integration and playtesting) can verify the full game loop with visible upgrade and prestige feedback
- Frame height is stable — no layout jumps expected during playtesting

---
*Phase: 03-upgrades-and-prestige*
*Completed: 2026-02-21*

## Self-Check: PASSED

- FOUND: renderer.py
- FOUND: 03-03-SUMMARY.md
- FOUND: commit 7fb3c5e
