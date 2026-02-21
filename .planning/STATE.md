# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-02-20)

**Core value:** Chaque session doit donner envie de revenir — la progression visible (points/sec, upgrades, prestige) crée la boucle addictive.
**Current focus:** Phase 2 - Generators and Save

## Current Position

Phase: 2 of 4 (Generators and Save)
Plan: 1 of 4 in current phase — COMPLETE
Status: In progress
Last activity: 2026-02-21 — Completed 02-01 generator data model + TDD (15 tests pass)

Progress: [█████░░░░░] 31%

## Performance Metrics

**Velocity:**
- Total plans completed: 5
- Average duration: 4.4 min
- Total execution time: 0.37 hours

**By Phase:**

| Phase | Plans | Total | Avg/Plan |
|-------|-------|-------|----------|
| 01-core-loop | 4 | 21 min | 5.25 min |
| 02-generators-and-save | 1 | 2 min | 2 min |

**Recent Trend:**
- Last 5 plans: 4 min, 9 min, 3 min, 5 min, 2 min
- Trend: Stable

*Updated after each plan completion*
| Phase 01 P02 | 9 | 2 tasks | 2 files |
| Phase 01 P03 | 3 | 1 task | 1 file |
| Phase 01 P04 | 5 | 2 tasks | 1 file |
| Phase 02 P01 | 2 | 1 task (TDD) | 2 files |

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
- [01-03]: ctypes SetConsoleMode(ENABLE_VIRTUAL_TERMINAL_PROCESSING) for Windows ANSI — os.system('') trick unreliable per RESEARCH.md
- [01-03]: ERASE_DOWN appended after every frame — prevents ghost text on terminal resize (Pitfall 5 in RESEARCH.md)
- [01-04]: Input drained before tick gate — SPACE clicks registered immediately on every loop iteration, not just render ticks
- [01-04]: Triple cleanup registration (atexit + SIGINT + try/finally) — all exit paths covered, terminal always restored
- [02-01]: GeneratorDef is a frozen dataclass — immutable config, safe to use as dict key if needed
- [02-01]: GROWTH_RATE = 1.15 as module-level constant — single source of truth for cost scaling
- [02-01]: int() truncation (not round()) for generator_cost — matches plan spec: int(10 * 1.15^1) = 11 not 12

### Pending Todos

None yet.

### Blockers/Concerns

- [Phase 3]: Prestige game balance (time-to-prestige target: 5-10 min) requires playtesting — cost curve constants cannot be tuned by research alone

## Session Continuity

Last session: 2026-02-21
Stopped at: Completed 02-01-PLAN.md — generator data model TDD, 15 tests pass, state.py extended
Resume file: None
