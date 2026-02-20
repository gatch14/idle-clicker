# Project Research Summary

**Project:** spaceinvader
**Domain:** Python terminal idle clicker game (stdlib only, cross-platform)
**Researched:** 2026-02-20
**Confidence:** HIGH (stack, architecture); MEDIUM (pitfalls, game balance specifics)

## Executive Summary

This is a terminal-based idle clicker game implemented in Python using only the standard library, runnable with `python game.py` on Windows, Linux, and Mac. The genre is well-understood: a click action earns resources, passive generators automate production, upgrades multiply output, and a prestige system provides the long-term reset loop. Research across all four files points to a single, non-negotiable architectural decision that shapes everything else: **curses is not available on Windows without pip**, so the rendering and input layers must use ANSI escape codes and `msvcrt`/`termios` respectively, with platform detection at startup. Every other decision flows from this constraint.

The recommended implementation is a single-threaded `while True:` game loop with delta-time accumulation, a thin platform-abstracted input handler, ANSI cursor-home rendering (not `os.system('clear')`), JSON save/load with atomic writes, and a data-driven catalogue for generators and upgrades. All four research files converge on avoiding threads, asyncio, curses, and external libraries. The game loop architecture is simple by design — 10Hz ticks are imperceptible to players and eliminate all concurrency complexity. The 7-file module structure (`game.py`, `state.py`, `engine.py`, `upgrades.py`, `input_handler.py`, `renderer.py`, `save_manager.py`) cleanly isolates platform concerns, game math, and persistence from one another.

The top risks are: using curses and discovering the Windows breakage late (unrecoverable without a full UI rewrite), using blocking `input()` in the game loop (breaks idle production), and using floating-point accumulators that silently freeze at 10^15+ points. All three are Phase 1 decisions — they must be established correctly in the foundation or they require expensive refactoring later. Game balance (time-to-prestige, generator cost curves) is the lowest-confidence area and requires playtesting rather than research to resolve.

---

## Key Findings

### Recommended Stack

The entire game runs on Python 3.7+ stdlib with zero external dependencies. The minimum version is 3.7 for `dataclasses`; 3.4+ suffices if plain dicts are used for state. The most important modules are: `sys`/`os`/`msvcrt`/`termios`/`select` for cross-platform input; `sys.stdout` with ANSI codes for rendering; `time.monotonic()` for delta timing; `threading.Event` (avoided in simple loop design) or just `time.sleep()`; `json`/`pathlib` for save/load; `atexit`/`signal` for exit hooks.

**Core technologies:**
- `sys`, `os`, `msvcrt` (Windows), `termios`/`select` (POSIX): non-blocking keyboard input — the only stdlib cross-platform approach without pip
- `sys.stdout` + ANSI escape codes: flicker-free terminal rendering — replaces curses entirely, works on Windows 10+
- `time.monotonic()`: delta-time game loop pacing — immune to NTP drift and Windows timer resolution inaccuracy
- `json` + `pathlib.Path.home()`: save/load to a consistent, writable location cross-platform
- `atexit` + `signal.SIGINT`: guaranteed save on all exit paths including Ctrl+C
- `dataclasses` (optional): clean game state model with less boilerplate than plain dicts

**What NOT to use:** `curses` (absent on Windows stdlib), `blessed`/`urwid`/`windows-curses` (require pip), `input()` in the game loop (blocking), `asyncio` or `threading` for the tick loop (unnecessary complexity), `tkinter`/`pygame` (out of scope), `ANSI sequences` via `os.system()` subprocess (slow and flickery), `float` for accumulator state (precision cliff at 10^15).

See [STACK.md](.planning/research/STACK.md) for full rationale and code patterns.

### Expected Features

The genre's core loop is: click to earn, buy generators to automate, buy upgrades to multiply, prestige to reset with a bonus. Research confirms a lean MVP of 9 P1 features is sufficient for a complete, addictive loop. Polish features are clearly separated as P2/P3.

**Must have (table stakes — v1 launch):**
- Click-to-earn (spacebar → points) — the defining action; without it there is no game
- 4 generator tiers with exponential cost scaling (`base * 1.07^qty`) — automation unlocking automation
- Click multiplier + global production multiplier upgrades — strategic decisions
- Dynamic terminal refresh with current points, pts/sec, generator counts, upgrade list — core feedback loop
- Number formatting (K/M/B/T abbreviations) — required from session one, not a polish step
- Persistent JSON save on exit + load on start — zero retention without this
- Prestige system (single tier, flat multiplier ~1.5x) — long-term loop; game ends without it
- Visible production rate (pts/sec, always displayed) — players must see generator impact
- Exponential cost scaling — the genre math contract

**Should have (competitive — v1.x after validation):**
- Offline progress calculation (timestamp delta on load, capped at 8 hours) — drives return-to-play
- Milestone unlock reveals (`[???]` slots) — discovery moments, zero architectural cost
- Click combo/burst mode (rapid clicks → temporary multiplier) — rewards active play
- First-run hint sequence (contextual, one-time per unlock) — removes onboarding friction

**Defer (v2+):**
- Production breakdown display (per-generator contribution) — UX polish
- Named prestige tiers / lore text — flavor, zero gameplay change
- Second prestige tier / prestige upgrades — only meaningful after players reach prestige multiple times

**Anti-features to reject:** Sound effects (no stdlib audio), achievement system (milestone reveals serve the same purpose cheaper), cloud save (requires network/auth), minigames (10x implementation cost), OOP class hierarchy for game entities (PROJECT.md explicitly flags "pas d'OOP excessive").

See [FEATURES.md](.planning/research/FEATURES.md) for full dependency graph and prioritization matrix.

### Architecture Approach

The architecture is a single-threaded fixed-timestep game loop with clean module boundaries. The loop sequence each tick: poll input (non-blocking) → handle input (mutate state) → update simulation (delta-time accumulation) → render (ANSI overwrite) → sleep. All game math lives in `engine.py`, all platform branching lives in `input_handler.py`, all display logic lives in `renderer.py`. The `GameState` is the single source of truth, never computed values. `upgrades.py` is a data catalogue — adding content requires only appending to a list, not editing logic.

**Major components:**
1. `game.py` — thin orchestrator; main loop, atexit/SIGINT hooks, wires all modules; entry point
2. `state.py` — `GameState` dataclass; pure data, no side-effect methods; enables trivial save/load
3. `engine.py` — `compute_pps()`, delta-time accumulation, purchase validation; all math isolated; unit-testable
4. `upgrades.py` — `Generator` and `Upgrade` catalogue; data-driven; balance tuning is a one-line change
5. `input_handler.py` — cross-platform `get_input()`; all platform branching contained here; rest of code is OS-agnostic
6. `renderer.py` — builds frame string, writes via ANSI cursor-home; read-only view of state; never mutates
7. `save_manager.py` — atomic JSON serialize/deserialize; `Path.home()` for consistent save location
8. `prestige.py` — added after core loop; `RunState`/`PersistentState` split enforces reset correctness

**Key architectural decisions:**
- Simple loop over threading: no race conditions, no GIL contention, no debugging complexity
- ANSI over curses: cross-platform stdlib compliance; cursor-home overwrite eliminates flicker
- Delta-time over fixed-tick math: production rate accurate regardless of sleep imprecision
- `int` accumulators over `float`: avoids precision cliff at 10^15+
- `RunState`/`PersistentState` split: prestige reset is replacing a struct, not zeroing individual fields

See [ARCHITECTURE.md](.planning/research/ARCHITECTURE.md) for full component boundary table, data flow diagrams, and anti-patterns.

### Critical Pitfalls

Seven pitfalls were identified across the research. The top five by recovery cost:

1. **Windows curses incompatibility** (recovery: HIGH) — `import curses` throws `ModuleNotFoundError` on Windows without pip. Prevention: commit to ANSI + `msvcrt` from Phase 1, day one. Never write a single `import curses` line.

2. **Blocking keyboard input** (recovery: MEDIUM) — `input()` halts the game loop; idle production freezes between keypresses. Prevention: non-blocking `msvcrt.kbhit()` / `termios`+`select.select()` from the first runnable loop. The game loop must never block on I/O.

3. **Float precision loss at large numbers** (recovery: MEDIUM) — Python floats silently drop increments above ~10^15. Production counter appears frozen late-game. Prevention: store all accumulators as `int`; use float only for rate display at render time.

4. **Save file corruption from non-atomic writes** (recovery: LOW if caught early) — `json.dump()` to the final file directly is not atomic; Ctrl+C mid-write corrupts the save. Prevention: write to temp file, `os.replace()` atomically; register `signal.SIGINT` explicitly.

5. **Prestige state leakage** (recovery: MEDIUM) — prestige reset that manually zeroes fields one-by-one always misses a field as state grows. Prevention: model `RunState` (resets) and `PersistentState` (persists) as separate structures from Phase 2; prestige replaces the run struct entirely.

Additional pitfalls: terminal flicker from `os.system('clear')` (use ANSI cursor-home instead; 3 lines of code); Windows `time.sleep()` drift of 10-30ms (use `time.monotonic()` delta, not fixed-tick math).

See [PITFALLS.md](.planning/research/PITFALLS.md) for full checklist, recovery cost table, and integration gotchas.

---

## Implications for Roadmap

Based on combined research, the natural phase structure is driven by: (1) the rendering/input foundation must exist before any game logic can be tested; (2) the game state model must exist before any feature can be built; (3) the core loop must be playable before validation features like prestige make sense; (4) long-term loops (prestige) require the short-term loop (generators + upgrades) to be stable first.

### Phase 1: Foundation — Game Loop, Rendering, Input

**Rationale:** All three critical Phase 1 pitfalls (curses incompatibility, blocking input, terminal flicker, loop drift) must be resolved before any game logic is written. The rendering and input strategies are irreversible decisions that propagate through the entire codebase. Getting these wrong requires rewriting the UI layer.

**Delivers:** A runnable game loop that renders a placeholder UI, accepts non-blocking keyboard input on Windows and Linux/Mac, refreshes at 10 FPS without flicker, and exits cleanly. No game logic — just the shell.

**Implements:** `game.py` (main loop with delta-time), `input_handler.py` (cross-platform `get_input()`), `renderer.py` (ANSI cursor-home frame render), `state.py` (empty `GameState` skeleton)

**Avoids:** Windows curses incompatibility, blocking input, terminal flicker, loop drift (all Phase 1 pitfalls per PITFALLS.md)

**Research flag:** Standard patterns — ANSI rendering and msvcrt/termios input are well-documented. Skip `research-phase`.

---

### Phase 2: Core Game State and Click Mechanic

**Rationale:** Click-to-earn is the genre's defining action and the base currency for all subsequent features. The `GameState` model and `int` accumulator pattern must be established before generator math is added — retrofitting the accumulator type after generators are wired causes save migration problems.

**Delivers:** Clicking (spacebar) earns points displayed in real time. Points/sec shows as 0. Number formatting (K/M/B/T) implemented. State model is correct and save-ready.

**Implements:** `state.py` (full `GameState` with `RunState`/`PersistentState` split), `engine.py` (click handler, `compute_pps()` stub), number formatting utility

**Avoids:** Float precision loss (int accumulators established here), prestige state leakage (RunState/PersistentState split established here before complexity grows)

**Research flag:** Standard patterns — well-documented idle game math. Skip `research-phase`.

---

### Phase 3: Generators and Auto-Production

**Rationale:** Generators are the feature dependency hub — upgrades multiply generators, prestige resets generators, offline progress requires a stable generator rate. The exponential cost formula and delta-time accumulation must be correct here; balance tuning happens via playtesting, not architecture.

**Delivers:** 4 generator tiers purchasable with points. Each generator contributes to pts/sec. Pts/sec updates live. Exponential cost scaling (`base * 1.07^qty`). Generators persist in save.

**Implements:** `upgrades.py` (Generator catalogue, initial 4 tiers), `engine.py` (`compute_pps()` full implementation, purchase validation), `save_manager.py` (first working save/load with atomic write)

**Avoids:** Non-atomic save corruption (atomic write pattern must be in first save implementation), blocking input (already resolved in Phase 1)

**Research flag:** Generator cost math is standard genre formula. Save atomic write pattern is stdlib. Skip `research-phase`.

---

### Phase 4: Upgrades

**Rationale:** Upgrades require generators to exist (they multiply generator output and click value). Implementing upgrades before generators has no purpose — there is nothing to multiply. The data-driven catalogue pattern prevents hardcoded upgrade costs scattered across logic files.

**Delivers:** 5-6 hand-crafted upgrades (2-3 click multipliers, 2-3 global production multipliers). Each upgrade has a one-time cost, a flag, and a numeric effect applied in `compute_pps()`. Upgrades persist in save.

**Implements:** `upgrades.py` (Upgrade catalogue), `engine.py` (multiplier application in `compute_pps()`), `renderer.py` (upgrade list display with `[OWNED]` for purchased)

**Avoids:** Hardcoded upgrade costs in game logic (data-driven catalogue in `upgrades.py`)

**Research flag:** Standard patterns. Skip `research-phase`.

---

### Phase 5: Prestige System

**Rationale:** Prestige requires the core loop (generators + upgrades) to be stable and fun first. The `RunState`/`PersistentState` split established in Phase 2 makes this implementation clean. Prestige is the long-term loop — without it the game ends at the cost wall.

**Delivers:** Prestige available when `total_earned` exceeds threshold. Prestige resets `RunState` (points, generators, upgrades purchased) and increments `prestige_bonus` in `PersistentState`. Two-keypress confirmation prevents accidental resets. Prestige progress shown live in UI.

**Implements:** `prestige.py` (`can_prestige()`, `do_prestige()`, bonus calculation), `renderer.py` (prestige status line), `save_manager.py` (verify PersistentState survives round-trip)

**Avoids:** Prestige state leakage (RunState replacement, not field-by-field zero), save corruption on prestige trigger

**Research flag:** Prestige math formula is standard (`floor(sqrt(total_earned / THRESHOLD))`). Skip `research-phase`. Balance testing (time-to-prestige target: 5-10 minutes) requires playtesting.

---

### Phase 6: Polish and Retention Features

**Rationale:** These features add engagement depth but depend on the core loop being proven fun. Offline progress requires a stable pts/sec model. Milestone reveals require finalized generator count. These are v1.x features — add after validation, not before.

**Delivers:** Offline progress credited on load (capped at 8 hours, shows "Welcome back, you earned X"). Milestone unlock reveals (`[???]` slots that reveal at generator thresholds). Click combo/burst mode (rapid clicks → 5-second 2x multiplier). Optional: first-run hint sequence.

**Implements:** `save_manager.py` (timestamp-based offline progress on load), `renderer.py` (milestone reveal display), `engine.py` (combo tracking, burst multiplier timer)

**Avoids:** Infinite offline progress (capped — uncapped removes catch-up tension and kills return engagement)

**Research flag:** Offline progress timestamp delta is well-documented. Skip `research-phase`. Combo timing threshold requires playtesting.

---

### Phase Ordering Rationale

- **Foundation first:** The curses/ANSI decision and non-blocking input pattern are irreversible. Phase 1 locks these in before any game code is written.
- **State model before features:** The `RunState`/`PersistentState` split and `int` accumulator type must precede generator math or they require a state migration to fix later.
- **Generators before upgrades:** Upgrades multiply generators. There is nothing to multiply without generators. The feature dependency graph in FEATURES.md is explicit on this.
- **Core loop before prestige:** Prestige is a reset mechanic layered on top of a working loop. Building it before the loop is fun wastes balance-tuning effort.
- **Polish after validation:** Offline progress, milestones, and combos are retention features. Adding them before the core loop is proven fun risks over-engineering a game that needs balance work first.

### Research Flags

Phases with standard patterns (skip `research-phase`):
- **Phase 1:** ANSI rendering and cross-platform non-blocking input are fully documented in Python stdlib docs. Patterns are definitive.
- **Phase 2:** Click-to-earn and int accumulator pattern are trivial. Number formatting is a well-known K/M/B/T ladder.
- **Phase 3:** Exponential cost formula (`base * growth^qty`, growth=1.07-1.15) is documented across multiple authoritative idle game sources. Atomic JSON write is stdlib.
- **Phase 4:** Data-driven upgrade catalogue is a standard software pattern.
- **Phase 5:** Prestige math formula is documented. `RunState`/`PersistentState` split is a clean architectural pattern.
- **Phase 6:** Offline progress timestamp calculation is well-documented.

Phases that may need targeted investigation during planning:
- **Phase 5 (game balance):** Time-to-prestige target (5-10 minutes) and upgrade cost balance are NOT resolvable by research — they require playtesting iterations. Flag this during planning as "balance tuning sprint after Phase 5 implementation."
- **Phase 1 (Windows ANSI compatibility):** ANSI codes work in Windows 10+ Terminal but may produce garbage in legacy CMD.exe. Verify `os.system('')` trick for enabling VT processing, and plan a fallback test on the actual target environment.

---

## Confidence Assessment

| Area | Confidence | Notes |
|------|------------|-------|
| Stack | HIGH | All recommendations sourced from official Python docs. The curses/Windows limitation is documented by CPython itself. No ambiguity. |
| Features | HIGH (genre patterns) / MEDIUM (terminal specifics) | Genre mechanics are extremely well-documented. Terminal-Python implementations are inferred from analogous systems — patterns are correct but terminal-specific nuances may surface. |
| Architecture | HIGH (loop design) / MEDIUM (cross-platform input) | Single-threaded loop and module boundaries sourced from official docs and well-verified patterns. Cross-platform input has MEDIUM confidence — multiple community sources agree, one source returned 403. |
| Pitfalls | MEDIUM | Core pitfalls cross-verified across multiple sources. Game balance/timing items are LOW confidence — no Python terminal idle game post-mortems exist; inferred from web idle game sources. |

**Overall confidence:** HIGH for implementation approach; MEDIUM for game balance tuning.

### Gaps to Address

- **Game balance (LOW confidence):** Cost curves, upgrade pricing, and time-to-prestige targets are not resolvable through research. Plan an explicit playtesting sprint after Phase 5 to tune these values. The formulas are correct; the constants need empirical tuning.
- **Windows ANSI in legacy CMD.exe:** Modern Windows Terminal supports ANSI natively. Legacy `cmd.exe` requires enabling `ENABLE_VIRTUAL_TERMINAL_PROCESSING` via `ctypes`. Test on the actual target environment during Phase 1 and build a clean fallback (`os.system('cls')` with graceful degradation) if needed.
- **Save file location on multi-user systems:** `Path.home()` is correct for single-user scenarios. No research was conducted on shared/multi-user deployment. Treat as out of scope for v1 but note for documentation.

---

## Sources

### Primary (HIGH confidence)
- [Python docs: curses](https://docs.python.org/3/library/curses.html) — Windows unavailability, rendering patterns
- [Python Curses HOWTO](https://docs.python.org/3/howto/curses.html) — nodelay, noutrefresh, doupdate, wrapper
- [Python docs: msvcrt](https://docs.python.org/3/library/msvcrt.html) — Windows non-blocking input
- [Python docs: atexit](https://docs.python.org/3/library/atexit.html) — exit handler registration
- [Python docs: signal](https://docs.python.org/3/library/signal.html) — SIGINT handling
- [CPython issue #98318](https://github.com/python/cpython/issues/98318) — atexit does not fire on signals

### Secondary (MEDIUM confidence)
- [The Math of Idle Games, Part I — Kongregate/GDC](https://blog.kongregate.com/the-math-of-idle-games-part-i/) — exponential cost formulas, progression math
- [Incremental game — Wikipedia](https://en.wikipedia.org/wiki/Incremental_game) — genre mechanics overview
- [Python asyncio vs threading — JetBrains](https://blog.jetbrains.com/pycharm/2025/06/concurrency-in-async-await-and-threading/) — threading vs asyncio tradeoffs
- [Windows ANSI/VT100 — Python bug tracker #40134](https://bugs.python.org/issue40134) — ANSI on Windows
- [Dealing with huge numbers in idle games — InnoGames](https://blog.innogames.com/dealing-with-huge-numbers-in-idle-games/) — float precision, number display
- [Atomic file operations — iifx.dev](https://iifx.dev/en/articles/460341744/) — safe JSON write pattern
- [Taking Games Apart: Idle Clicker — Medium](https://allbitsequal.medium.com/taking-games-apart-how-to-design-a-simple-idle-clicker-6ca196ef90d6) — design anatomy
- [Lessons of my first incremental game — Game Developer](https://www.gamedeveloper.com/design/lessons-of-my-first-incremental-game) — scope/balance pitfalls post-mortem

### Tertiary (LOW confidence)
- [Clicker Game Architecture — Medium/Tommcfly](https://medium.com/@tommcfly2025/clicker-games-a-technical-exploration-of-incremental-system-architecture-b6d842e6963e) — component patterns (403 on fetch, WebSearch only)
- [Balancing Tips: Idle Idol — Game Developer](https://www.gamedeveloper.com/design/balancing-tips-how-we-managed-math-on-idle-idol/) — balance tuning (needs validation against actual game feel)

---
*Research completed: 2026-02-20*
*Ready for roadmap: yes*
