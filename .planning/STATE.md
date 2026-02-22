# Project State

## Project Reference

See: .planning/PROJECT.md (updated 2026-02-22)

**Core value:** Chaque session doit donner envie de revenir — la progression visible (points/sec, upgrades, prestige) crée la boucle addictive.
**Current focus:** v1.0 MVP archived — planning next milestone

## Current Position

Phase: 6 of 6 (Prestige Shop and Generator Tiers) — COMPLETE
Plan: 5 of 5 in current phase — COMPLETE (06-05 done)
Status: Phase 6 Plan 05 complete — human play-test verified all 7 Phase 6 success criteria; PP economy, prestige shop, Mine/Laboratory generators, persistence all confirmed; PROJECT COMPLETE
Last activity: 2026-02-22 — Completed 06-05 — human verification plan (2 tasks, 0 files changed)

Progress: [████████████████████] 100%

## Performance Metrics

**Velocity:**
- Total plans completed: 10
- Average duration: 3.0 min
- Total execution time: 0.50 hours

**By Phase:**

| Phase | Plans | Total | Avg/Plan |
|-------|-------|-------|----------|
| 01-core-loop | 4 | 21 min | 5.25 min |
| 02-generators-and-save | 4 | 5 min | 1.25 min |
| 03-upgrades-and-prestige | 4 | 12 min | 3.0 min |

**Recent Trend:**
- Last 5 plans: 2 min, 1 min, 2 min, 2 min, 3 min
- Trend: Stable

*Updated after each plan completion*
| Phase 01 P02 | 9 | 2 tasks | 2 files |
| Phase 01 P03 | 3 | 1 task | 1 file |
| Phase 01 P04 | 5 | 2 tasks | 1 file |
| Phase 02 P01 | 2 | 1 task (TDD) | 2 files |
| Phase 02-generators-and-save P02 | 1 | 1 tasks | 1 files |
| Phase 02-generators-and-save P03 | 1 | 1 task | 1 file |
| Phase 02-generators-and-save P04 | 2 | 1 task | 1 file |
| Phase 02-generators-and-save P05 | 5 | 1 task (human-verify) | 0 files |
| Phase 03-upgrades-and-prestige P01 | 2 | 3 tasks (TDD) | 2 files |
| Phase 03-upgrades-and-prestige P03 | 3 | 1 task | 1 file |
| Phase 03-upgrades-and-prestige P02 | 2 | 2 tasks | 3 files |
| Phase 03-upgrades-and-prestige P04 | 5 | 1 task (human-verify) | 1 file |
| Phase 05-achievements P01 | 2 | 2 tasks | 2 files |
| Phase 05-achievements P02 | 2 | 3 tasks | 3 files |
| Phase 05-achievements P03 | 5 | 2 tasks (human-verify) | 0 files |
| Phase 06-prestige-shop-and-generator-tiers P03 | 1 | 1 tasks | 1 files |
| Phase 06 P02 | 2 | 1 tasks | 1 files |
| Phase 06-prestige-shop-and-generator-tiers P04 | 3 | 2 tasks | 1 files |
| Phase 06-prestige-shop-and-generator-tiers P05 | 3 | 2 tasks (human-verify) | 0 files |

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
- [Phase 02-02]: os.replace() used instead of os.rename() — handles pre-existing destination on Windows without FileExistsError
- [Phase 02-02]: mkstemp(dir=SAVE_PATH.parent) ensures temp file is on same filesystem as target, required for atomic os.replace()
- [Phase 02-02]: pts_per_sec excluded from save; recalculated via _recalculate_pps() on load — never persisted as it is always derivable
- [02-03]: BOLD/DIM for affordability (no color) — bold/dim is cross-platform, color requires knowing terminal color scheme
- [02-03]: RESET appended to every styled row — prevents style bleed into adjacent rows and footer (RESEARCH.md Pitfall 3)
- [02-03]: content_height = len(lines) not hardcoded — handles dynamic content correctly on resize (RESEARCH.md Pitfall 4)
- [02-03]: Empty-string placeholder for status_line when no status_msg — keeps frame height stable, prevents layout jump
- [02-04]: save(state) is FIRST call in _cleanup() — before renderer.cleanup() and kb._restore() so terminal alive during write
- [02-04]: STATUS_DURATION = 20 ticks = 1 second at 20 Hz — brief enough not to annoy, long enough to read
- [02-04]: int(pts_per_sec * TICK_INTERVAL) preserves points-as-int invariant — no float accumulation
- [02-04]: Generator hotkeys in else-branch — SPACE/Q take priority; break after match prevents double-dispatch
- [02-04]: save() NOT called inside _game_loop — only on exit via _cleanup() (avoids disk I/O every tick)
- [03-01]: UpgradeDef is a frozen dataclass — immutable config, consistent with GeneratorDef pattern
- [03-01]: Hotkeys z/x/c/v chosen — no conflicts with generators (a/s/d) or game keys (q/space)
- [03-01]: click_multiplier stored as int via int() cast — always a power of 2, matches plan spec
- [03-01]: Prestige bonus applied in _recalculate_pps only (not _recalculate_multipliers) — avoids double-application (Pitfall 4 from RESEARCH.md)
- [03-01]: prestige_reset calls _recalculate_pps at end — ensures pts_per_sec is consistent on return
- [03-01]: UPGRADES defined before GameState at module level — required since GameState.upgrades_bought default_factory references len(UPGRADES)
- [03-03]: Upgrade rows never hidden when bought — show [OWNED] in DIM to maintain constant frame height (avoids Pitfall 5 from RESEARCH.md)
- [03-03]: Prestige trigger row always visible — BOLD when total_earned >= PRESTIGE_THRESHOLD, DIM otherwise (mirrors generator affordability convention)
- [03-03]: Footer includes [P] Prestige hint explicitly alongside upgrade and generator hotkeys — full discoverability
- [Phase 03-02]: PRESTIGE_HOTKEY defined in state.py for clean importability by any module
- [Phase 03-02]: _recalculate_multipliers must precede _recalculate_pps in load() — gen_multiplier required before pps formula runs
- [03-04]: int(pps * TICK_INTERVAL) truncation replaced with fractional accumulator in game.py — prevents silent zeroing of passive income at low pps values (e.g. 0.10 pps * 0.05s = 0.005, previously truncated to 0)
- [03-04]: PRESTIGE_THRESHOLD = 1,000,000 confirmed by play-test — no balance adjustment needed
- [Phase 05-achievements]: AchievementDef uses field(compare=False, hash=False) on condition — callable excluded from __eq__/__hash__ to avoid unhashable type errors on frozen dataclass
- [Phase 05-achievements]: ACHIEVEMENTS defined before GameState — GameState.achievements_unlocked default_factory needs len(ACHIEVEMENTS) at class-definition time (same constraint as UPGRADES)
- [Phase 05-achievements]: Lambda predicate bodies evaluated lazily — lambdas referencing GameState fields defined before GameState class are safe because GameState exists by first call time
- [05-02]: STATUS_DURATION * 4 for achievement notifications — ~4 seconds, more prominent than standard 1s error messages
- [05-02]: _check_achievements placed after status timer countdown — timer may clear old message in same tick, freeing slot for achievement notification
- [05-02]: _sync_achievements on load does NOT set status_msg — prevents spurious notifications for already-met conditions
- [05-02]: Backward-compat padding (raw_ach + [False]*n_ach)[:n_ach] — plain [:n_ach] does not pad short lists; handles saves with fewer achievements than current tuple
- [Phase 06-03]: PRESTIGE_THRESHOLD removed from game.py import — effective_prestige_threshold replaces all raw threshold comparisons
- [Phase 06-03]: _recalculate_multipliers called after prestige_reset in game.py — shop effects (which survive reset) must be re-applied to restored state
- [Phase 06-03]: No additional generator hotkey code needed in game.py — GENERATORS tuple extended in 06-01, existing loop handles all 5 generators
- [Phase 06-02]: PRESTIGE_SHOP added to save.py imports for n_pshop = len(PRESTIGE_SHOP) in backward-compat load
- [Phase 06-02]: prestige_shop_bought uses same slice-pad pattern as achievements_unlocked — (raw_pshop + [False]*n_pshop)[:n_pshop]
- [Phase 06-02]: pp_balance and prestige_shop_bought are permanent meta-currency — explicitly NOT in 'Derived fields NOT saved' comment block
- [06-04]: PRESTIGE_THRESHOLD removed from renderer import — effective_prestige_threshold() is the sole source for threshold display in renderer
- [06-04]: Prestige shop rows always rendered (stable frame height) — same convention as upgrades showing [OWNED] when bought
- [06-04]: top_pad=0 accepted for 27-line frame in 24-row terminal — content-first, no truncation per RESEARCH.md Pitfall 4
- [06-05]: PP showing 0 after prestige was correct behavior — user spent 1 PP on Iron Will immediately after prestiging, confirmed by human play-test

### Roadmap Evolution

- Phase 5 added: Achievements
- Phase 6 added: Prestige Shop and Generator Tiers

### Pending Todos

None yet.

### Blockers/Concerns

None.

## Session Continuity

Last session: 2026-02-22
Stopped at: Completed 06-05-PLAN.md — human verification approved; all 7 Phase 6 criteria confirmed; PROJECT COMPLETE
Resume file: None
