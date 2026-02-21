---
phase: 02-generators-and-save
plan: "03"
subsystem: ui
tags: [ansi, renderer, terminal, generators]

# Dependency graph
requires:
  - phase: 02-01
    provides: GENERATORS tuple, generator_cost(), GameState with owned/status_msg fields
provides:
  - renderer.py extended with generator shop display (BOLD/DIM affordability, status message, dynamic height)
affects: [02-04, 03-prestige]

# Tech tracking
tech-stack:
  added: []
  patterns: [ANSI BOLD/DIM styling per row with RESET to prevent style bleed, dynamic content_height via len(lines)]

key-files:
  created: []
  modified: [renderer.py]

key-decisions:
  - "BOLD for affordable generator rows, DIM for unaffordable — no color (bold/dim is cross-platform)"
  - "RESET appended to every styled row — prevents style bleed into adjacent rows and footer"
  - "content_height computed from len(lines), not hardcoded — handles dynamic content correctly on resize"
  - "Status line placeholder (empty string) always occupies a line — prevents layout height jumping"
  - "PTS/SEC shown on separate line below Points — matches RESEARCH.md recommendation"

patterns-established:
  - "ANSI style constants (BOLD/DIM/RESET) defined at module level for reuse"
  - "_format_gen_row() helper separates row formatting from frame assembly"
  - "lines list assembled first, then height computed from len(lines) — clean separation of layout from rendering"

requirements-completed: [GEN-01, GEN-02]

# Metrics
duration: 1min
completed: 2026-02-21
---

# Phase 2 Plan 03: Generator Shop Renderer Summary

**ANSI terminal renderer extended with data-driven generator shop: affordability highlighting (BOLD/DIM per row), status message area, and dynamic frame height computed from content**

## Performance

- **Duration:** 1 min
- **Started:** 2026-02-21T06:01:10Z
- **Completed:** 2026-02-21T06:02:19Z
- **Tasks:** 1
- **Files modified:** 1

## Accomplishments
- Generator shop rendered below stats block: header, 3 rows ([A] Cursor, [S] Granny, [D] Factory) with cost/pps/owned
- Affordability highlighting: BOLD when player has enough points, DIM when they cannot afford
- RESET appended to every styled row — no style bleed into adjacent rows or footer
- Stats block now shows Points and PTS/SEC on two separate lines
- content_height computed from len(lines) — eliminates ghost text on resize
- Footer extended with generator hotkey hints
- All 15 existing generator tests still pass

## Task Commits

Each task was committed atomically:

1. **Task 1: Extend renderer.py with generator rows, affordability highlight, dynamic content height** - `2dde52b` (feat)

**Plan metadata:** (docs commit — see below)

## Files Created/Modified
- `renderer.py` - Extended _build_frame() with generator shop, added _format_gen_row() helper, BOLD/DIM/RESET constants, imports for GENERATORS and generator_cost

## Decisions Made
- BOLD for affordable rows, DIM for unaffordable: no color (bold/dim is cross-platform terminal safe)
- RESET always appended at end of each styled row: prevents style bleed (per RESEARCH.md Pitfall 3)
- Empty-string placeholder for status_line when no status_msg: keeps frame height stable
- content_height = len(lines) not hardcoded: correct on any number of generators (per RESEARCH.md Pitfall 4)

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness
- Renderer is fully data-driven and ready for Plan 04 (game.py purchase logic)
- Generator hotkey [A]/[S]/[D] press handling needs wiring in game.py
- status_msg field in GameState already exists; game.py sets it on failed purchase

---
*Phase: 02-generators-and-save*
*Completed: 2026-02-21*
