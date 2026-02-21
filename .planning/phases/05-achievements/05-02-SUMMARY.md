---
phase: 05-achievements
plan: "02"
subsystem: ui
tags: [achievements, game-loop, save, renderer, persistence]

# Dependency graph
requires:
  - phase: 05-01
    provides: AchievementDef frozen dataclass, ACHIEVEMENTS tuple (7 entries), GameState.achievements_unlocked field
provides:
  - _check_achievements() wired into game loop tick gate (game.py)
  - achievements_unlocked persisted and loaded with backward-compat padding (save.py)
  - _sync_achievements() silent catch-up on load (save.py)
  - Achievements counter row always visible in renderer stats block (renderer.py)
affects:
  - 05-03
  - 06-prestige-shop-and-generator-tiers

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "Achievement check placed after status timer countdown so cleared slot receives notification in same tick"
    - "Backward-compat padding: (raw_list + [False]*n)[:n] ensures correct length even with older saves"
    - "_sync_achievements on load is silent — no status_msg — notifications only fire in live game loop"

key-files:
  created: []
  modified:
    - game.py
    - save.py
    - renderer.py

key-decisions:
  - "STATUS_DURATION * 4 for achievement notifications — ~4 seconds, more prominent than standard 1s messages"
  - "_check_achievements placed after status timer countdown — timer may clear old message in same tick, freeing slot"
  - "_sync_achievements does NOT set status_msg — prevents spurious notifications on load for already-met conditions"
  - "Backward-compat padding (raw_ach + [False]*n_ach)[:n_ach] — safe against saves with fewer achievements than current tuple"
  - "Do NOT add ACHIEVEMENTS import to renderer.py — only state.achievements_unlocked is needed"

patterns-established:
  - "Tick gate order: passive income -> status timer -> achievement check -> render"
  - "Load sequence: _recalculate_multipliers -> _recalculate_pps -> _sync_achievements"

requirements-completed:
  - RETN-02

# Metrics
duration: 2min
completed: 2026-02-21
---

# Phase 5 Plan 02: Achievement Wiring Summary

**Live achievement system: tick-gated predicate evaluation with status bar notifications, full save/load persistence with backward-compat padding, and always-visible N/M counter in the renderer stats block**

## Performance

- **Duration:** 2 min
- **Started:** 2026-02-21T00:35:29Z
- **Completed:** 2026-02-21T00:37:41Z
- **Tasks:** 3
- **Files modified:** 3

## Accomplishments
- `_check_achievements(state)` wired into the game loop tick gate — predicates evaluated every tick, first new unlock triggers status bar notification that respects existing messages
- `achievements_unlocked` persisted in savegame.json; `_sync_achievements` silently catches up achievements already satisfied on load without generating notifications
- Achievements counter row `Achievements: N/M` always visible in the renderer stats block, stable frame height regardless of unlock count

## Task Commits

Each task was committed atomically:

1. **Task 1: Add _check_achievements and wire into tick gate** - `40cfdb9` (feat)
2. **Task 2: Persist achievements_unlocked in save.py** - `4b7b565` (feat)
3. **Task 3: Add Achievements counter row to renderer** - `b4daab1` (feat)

## Files Created/Modified
- `game.py` - Added ACHIEVEMENTS import, _check_achievements function, and tick gate call
- `save.py` - Added ACHIEVEMENTS import, achievements_unlocked to save payload, _sync_achievements function, backward-compat load with padding, updated docstring
- `renderer.py` - Added ach_count/ach_total computation and line_achievements in _build_frame stats block

## Decisions Made
- STATUS_DURATION * 4 for achievement notifications (~4 seconds): more significant events than standard 1s error messages
- _check_achievements placed after status timer countdown: if timer reaches 0 in same tick, slot is free for achievement notification
- _sync_achievements does not set status_msg: prevents a flood of notifications on load for achievements already satisfied in a previous session
- Backward-compat padding `(raw_ach + [False]*n_ach)[:n_ach]`: plain `[:n_ach]` slice does not pad short lists; this form handles saves with fewer achievements than current tuple safely

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered
None

## User Setup Required
None - no external service configuration required.

## Next Phase Readiness
- Achievement system fully operational: predicates fire every tick, notifications appear in status bar, progress persists across sessions, counter always visible
- Ready for Phase 5 Plan 03 (if any) or Phase 6 (Prestige Shop and Generator Tiers)
- All 88 existing tests pass with 0 regressions

---
*Phase: 05-achievements*
*Completed: 2026-02-21*
