# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-02-20)

**Core value:** Chaque session doit donner envie de revenir — la progression visible (points/sec, upgrades, prestige) crée la boucle addictive.
**Current focus:** Phase 1 - Core Loop

## Current Position

Phase: 1 of 4 (Core Loop)
Plan: 3 of 4 in current phase
Status: In progress
Last activity: 2026-02-20 — Completed 01-03 renderer.py ANSI terminal rendering module

Progress: [███░░░░░░░] 19%

## Performance Metrics

**Velocity:**
- Total plans completed: 3
- Average duration: 5.3 min
- Total execution time: 0.27 hours

**By Phase:**

| Phase | Plans | Total | Avg/Plan |
|-------|-------|-------|----------|
| 01-core-loop | 3 | 16 min | 5.3 min |

**Recent Trend:**
- Last 5 plans: 4 min, 9 min, 3 min
- Trend: Stable

*Updated after each plan completion*
| Phase 01 P02 | 9 | 2 tasks | 2 files |
| Phase 01 P03 | 3 | 1 task | 1 file |

## Accumulated Context

### Decisions

Decisions are logged in PROJECT.md Key Decisions table.
Recent decisions affecting current work:

- [Phase 1]: Use ANSI escape codes (not curses) for rendering — curses unavailable on Windows stdlib
- [Phase 1]: Non-blocking input via msvcrt (Windows) / termios+select (POSIX) — never block the game loop
- [Phase 1]: Store all point accumulators as int — avoids float precision cliff at 10^15+
- [01-01]: Use stdlib unittest (not pytest) — no pip installs required
- [01-01]: format_number thresholds are simple comparisons — 999_999 returns '1000.0K' (not rounded to M), intentional per spec
- [01-02]: tty.setcbreak() chosen over tty.setraw() — preserves Ctrl+C signal handling on POSIX
- [01-02]: atexit.register(_restore) in KBHit.__init__ ensures terminal cleanup even on uncaught exceptions
- [Phase 01-02]: tty.setcbreak() chosen over tty.setraw() — preserves Ctrl+C signal handling on POSIX
- [Phase 01-02]: atexit.register(_restore) in KBHit ensures terminal cleanup even on uncaught exceptions
- [01-03]: ctypes SetConsoleMode(ENABLE_VIRTUAL_TERMINAL_PROCESSING) for Windows ANSI — os.system('') trick unreliable per RESEARCH.md
- [01-03]: ERASE_DOWN appended after every frame — prevents ghost text on terminal resize (Pitfall 5 in RESEARCH.md)

### Pending Todos

None yet.

### Blockers/Concerns

- [Phase 1 - RESOLVED by 01-03]: Windows legacy CMD.exe may not support ANSI natively — resolved: ctypes VT processing flag confirmed as correct approach
- [Phase 3]: Prestige game balance (time-to-prestige target: 5-10 min) requires playtesting — cost curve constants cannot be tuned by research alone

## Session Continuity

Last session: 2026-02-20
Stopped at: Completed 01-03-PLAN.md — renderer.py ANSI terminal rendering module
Resume file: None
