---
phase: 02-generators-and-save
plan: "02"
subsystem: persistence
tags: [json, stdlib, atomic-write, tempfile, os.replace]

# Dependency graph
requires:
  - phase: 02-generators-and-save
    provides: GameState dataclass, GENERATORS tuple, _recalculate_pps function from state.py
provides:
  - save(state) — atomic JSON write of {points, owned} to savegame.json using mkstemp + os.replace
  - load() — JSON read with GameState reconstruction and _recalculate_pps; falls back to fresh state on any error
affects: [game.py (Plan 04 wires save on exit and load on start)]

# Tech tracking
tech-stack:
  added: []
  patterns:
    - Atomic write via mkstemp + os.replace (never open(path, 'w') directly)
    - SAVE_PATH anchored to __file__ (not CWD) to prevent wrong-directory bugs
    - Derived fields excluded from save; recalculated on load
    - Ephemeral UI state excluded from save to prevent bleed-across-sessions

key-files:
  created:
    - save.py
  modified: []

key-decisions:
  - "os.replace() used instead of os.rename() — handles pre-existing destination file on Windows (os.rename() fails if target exists)"
  - "mkstemp dir= set to SAVE_PATH.parent — ensures temp and target are on same filesystem (required for atomic rename/replace)"
  - "pts_per_sec, running, status_msg, status_timer intentionally excluded from save — derived or ephemeral; saving them would cause state bleed"
  - "Broad except on (JSONDecodeError, KeyError, TypeError, ValueError) in load() — corruption must never crash the game"

patterns-established:
  - "Atomic file write: mkstemp in same dir + os.replace (use this pattern for any future file persistence)"
  - "SAVE_PATH = Path(__file__).parent / 'filename' — always anchor to module location, not CWD"

requirements-completed: [SAVE-01, SAVE-02, SAVE-03]

# Metrics
duration: 1min
completed: 2026-02-21
---

# Phase 2 Plan 02: Save/Load Persistence Summary

**Atomic JSON persistence via mkstemp + os.replace; load reconstructs pts_per_sec from owned counts with silent fallback on corruption**

## Performance

- **Duration:** 1 min
- **Started:** 2026-02-21T06:01:01Z
- **Completed:** 2026-02-21T06:01:58Z
- **Tasks:** 1
- **Files modified:** 1

## Accomplishments
- `save(state)` writes only `{points, owned}` to `savegame.json` atomically — Ctrl+C mid-write cannot corrupt the save file
- `load()` reads and reconstructs `GameState` with `_recalculate_pps()` call; falls back to `GameState()` on missing or corrupted file
- All ephemeral/derived fields (`pts_per_sec`, `running`, `status_msg`, `status_timer`) excluded from persisted data
- `SAVE_PATH` anchored to `__file__` — game saves to project directory regardless of launch CWD

## Task Commits

Each task was committed atomically:

1. **Task 1: Create save.py with atomic save() and load() with fallback** - `2f1eafe` (feat)

**Plan metadata:** (see final commit below)

## Files Created/Modified
- `save.py` — Atomic JSON persistence: save(state) and load() using stdlib json, os, tempfile, pathlib

## Decisions Made
- Used `os.replace()` not `os.rename()` — `os.rename()` raises `FileExistsError` on Windows if destination exists; `os.replace()` atomically overwrites on all platforms
- `mkstemp(dir=SAVE_PATH.parent)` — temp file in same directory as target ensures same filesystem, which is required for `os.replace()` to be atomic
- `pts_per_sec` recalculated on load via `_recalculate_pps()` — never saved, always derived from owned counts

## Deviations from Plan

None - plan executed exactly as written.

## Issues Encountered

None.

## User Setup Required

None - no external service configuration required.

## Next Phase Readiness
- `save.py` is ready to be imported by `game.py` in Plan 04 (game loop integration)
- `save(state)` on exit and `load()` on start are the only integration points needed
- No blockers

---
*Phase: 02-generators-and-save*
*Completed: 2026-02-21*
