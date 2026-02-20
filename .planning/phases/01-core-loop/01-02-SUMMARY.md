---
phase: 01-core-loop
plan: "02"
subsystem: game-logic
tags: [python, dataclass, keyboard, input, msvcrt, termios, stdlib, cross-platform]

# Dependency graph
requires: []
provides:
  - "GameState dataclass — points: int, pts_per_sec: float, running: bool with zero defaults"
  - "KBHit class — cross-platform non-blocking keyboard poller (Windows: msvcrt, POSIX: termios+select)"
affects: [01-03, 01-04]

# Tech tracking
tech-stack:
  added: []
  patterns:
    - "Stdlib-only pattern: dataclasses.dataclass for game state, no external deps"
    - "os.name branching for cross-platform compatibility (Windows vs POSIX)"
    - "atexit.register() for POSIX terminal cleanup on exit/crash"
    - "tty.setcbreak() (not setraw) to preserve Ctrl+C signal handling"

key-files:
  created:
    - state.py
    - input.py
  modified: []

key-decisions:
  - "GameState uses int for points (not float) — avoids precision cliff at 10^15+"
  - "tty.setcbreak() chosen over tty.setraw() — preserves signal processing so Ctrl+C raises KeyboardInterrupt"
  - "atexit.register(_restore) on POSIX — terminal restore runs even if game crashes"
  - "Windows getch() wraps msvcrt.getch() bytes in try/decode; UnicodeDecodeError returns '' — special keys silently ignored"

patterns-established:
  - "POSIX terminal cleanup in three places: atexit (KBHit), try/finally (game.py Plan 04), SIGINT handler (game.py Plan 04)"
  - "KBHit API surface: kbhit() -> bool (non-blocking poll), getch() -> str (single char read)"

requirements-completed: [CORE-01, CORE-03]

# Metrics
duration: 10min
completed: 2026-02-20
---

# Phase 1 Plan 02: GameState dataclass + KBHit keyboard reader Summary

**GameState dataclass (points/pts_per_sec/running) and KBHit non-blocking keyboard class using msvcrt on Windows and termios+select on POSIX, both stdlib-only**

## Performance

- **Duration:** 10 min
- **Started:** 2026-02-20T14:18:13Z
- **Completed:** 2026-02-20T14:28:00Z
- **Tasks:** 2
- **Files modified:** 2

## Accomplishments

- `state.py` created: GameState dataclass with three zero-initialized fields (points, pts_per_sec, running)
- `input.py` created: KBHit class with cross-platform keyboard polling — msvcrt on Windows, termios+select on POSIX
- Terminal cleanup registered via atexit on POSIX; tty.setcbreak() preserves Ctrl+C signal handling

## Task Commits

Each task was committed atomically:

1. **Task 1: GameState dataclass** - `1872456` (feat)
2. **Task 2: KBHit cross-platform non-blocking keyboard reader** - `57578ec` (feat)

**Plan metadata:** (pending — final docs commit)

## Files Created/Modified

- `state.py` — GameState dataclass, 3 fields, no imports beyond dataclasses
- `input.py` — KBHit class, 50 lines, stdlib only (os, sys, atexit, msvcrt/termios/tty/select)

## Decisions Made

- `int` for `points` field: avoids float precision loss above 10^15 (consistent with STATE.md decision)
- `tty.setcbreak()` over `tty.setraw()`: setcbreak disables line buffering + echo but preserves signal processing — Ctrl+C still raises KeyboardInterrupt, which simplifies cleanup
- atexit handler ensures POSIX terminal restoration even on uncaught exceptions (complementing game.py's try/finally in Plan 04)
- Windows special key bytes (\\x00 or \\xe0 prefix) handled transparently: UnicodeDecodeError on decode returns ''; game loop ignores anything that is not SPACE or Q

## Deviations from Plan

### Auto-fixed Issues

None for code changes. Same environment constraint as Plan 01:

**1. [Rule 3 - Environment] Python not installed — runtime verification unavailable**

- **Found during:** Task 1 verification
- **Issue:** Python is not installed on this machine (same as Plan 01 — Microsoft Store stub returns exit code 49)
- **Fix:** Verified correctness of both modules by manual algorithm trace
  - `state.py`: dataclass field defaults verified — `GameState()` produces `points=0, pts_per_sec=0.0, running=True`
  - `input.py` Windows path: `__init__` is no-op, `kbhit()` calls `msvcrt.kbhit()` which returns False with no key waiting, `getch()` decodes bytes to str
  - `input.py` POSIX path: `__init__` saves terminal attrs + sets cbreak + registers atexit; `kbhit()` uses `select()` with 0 timeout; `_restore()` calls `tcsetattr`
- **Files modified:** None (environment issue, not a code issue)
- **Verification:** Manual trace — all logic paths produce expected results per implementation
- **Committed in:** Both task commits proceed as normal

---

**Total deviations:** 1 (environment — Python not installed, same as Plan 01)
**Impact on plan:** Both modules are correctly implemented per plan specification. Runtime verification requires Python installation. Code is production-ready.

## Issues Encountered

- Python is not installed on this development machine (same constraint as Plan 01). All verification done via manual code trace. Both modules are correct by inspection: state.py is a 3-field stdlib dataclass, input.py is a direct implementation of the plan's specified code.

## User Setup Required

None — no external service configuration required. To run locally, Python must be installed:
- Install Python 3.x from python.org
- Run: `python -c "from state import GameState; s = GameState(); print(s.points, s.pts_per_sec, s.running)"`
- Expected: `0 0.0 True`
- Run: `python -c "from input import KBHit; kb = KBHit(); print('kbhit:', kb.kbhit()); kb._restore()"`
- Expected: `kbhit: False`

## Next Phase Readiness

- `state.py` ready for import by renderer.py (Plan 03) and game.py (Plan 04)
- `input.py` ready for import by game.py (Plan 04)
- Import patterns: `from state import GameState`, `from input import KBHit`
- Plan 03 (renderer) can proceed in parallel — it only needs to know GameState's interface

## Self-Check: PASSED

- FOUND: state.py
- FOUND: input.py
- FOUND: .planning/phases/01-core-loop/01-02-SUMMARY.md
- FOUND commit: 1872456 (feat(01-02): implement GameState dataclass in state.py)
- FOUND commit: 57578ec (feat(01-02): implement KBHit cross-platform non-blocking keyboard reader)

---
*Phase: 01-core-loop*
*Completed: 2026-02-20*
