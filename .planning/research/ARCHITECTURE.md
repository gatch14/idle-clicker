# Architecture Research

**Domain:** Python terminal idle clicker game
**Researched:** 2026-02-20
**Confidence:** HIGH (game loop patterns, component design) / MEDIUM (cross-platform input strategy)

## Standard Architecture

### System Overview

```
┌─────────────────────────────────────────────────────────────┐
│                      INPUT LAYER                            │
│  ┌──────────────────────────────────────────────────────┐   │
│  │  InputHandler (non-blocking keyboard poll)           │   │
│  │  Windows: msvcrt.kbhit() + msvcrt.getch()           │   │
│  │  Linux/Mac: termios + select (or curses nodelay)     │   │
│  └──────────────────────┬───────────────────────────────┘   │
├─────────────────────────┼───────────────────────────────────┤
│                      GAME LOOP                              │
│  ┌──────────────────────▼───────────────────────────────┐   │
│  │  main loop (time.sleep tick) — one thread, no async  │   │
│  │  1. poll input  2. update state  3. render  4. sleep  │   │
│  └──────┬────────────────────────────────────┬──────────┘   │
├─────────┼────────────────────────────────────┼──────────────┤
│         ▼    GAME STATE                      ▼              │
│  ┌─────────────┐  ┌──────────────┐  ┌──────────────────┐   │
│  │  Resources  │  │  Generators  │  │  Upgrades/Prestige│   │
│  │  (points,   │  │  (type, qty, │  │  (multipliers,    │   │
│  │   total)    │  │   base_rate) │  │   prestige_bonus) │   │
│  └──────┬──────┘  └──────┬───────┘  └────────┬─────────┘   │
│         └────────────────┴──────────────────┘              │
│                          │                                  │
├──────────────────────────┼──────────────────────────────────┤
│                      RENDER LAYER                           │
│  ┌──────────────────────▼───────────────────────────────┐   │
│  │  Renderer                                             │   │
│  │  Builds output string → prints to stdout              │   │
│  │  Cross-platform clear: os.system('cls'/'clear')       │   │
│  └──────────────────────────────────────────────────────┘   │
├─────────────────────────────────────────────────────────────┤
│                   PERSISTENCE LAYER                         │
│  ┌──────────────┐    ┌──────────────────────────────────┐   │
│  │  SaveManager │    │  save.json                        │   │
│  │  json.dump / │◄──►│  { points, generators[], prestige│   │
│  │  json.load   │    │    upgrades[], total_earned }     │   │
│  └──────────────┘    └──────────────────────────────────┘   │
└─────────────────────────────────────────────────────────────┘
```

### Component Responsibilities

| Component | Responsibility | Typical Implementation |
|-----------|----------------|------------------------|
| InputHandler | Poll keyboard without blocking game loop | `msvcrt.kbhit()`/`getch()` on Windows, `termios`+`select` on POSIX, or `curses` with `nodelay(True)` |
| GameLoop | Orchestrate each tick: input → update → render → sleep | `while True:` with `time.sleep(TICK)` |
| GameState | Single source of truth for all mutable game data | Python dataclass or plain dict; no external state |
| ResourceEngine | Compute points-per-second from generators + multipliers; accumulate on each tick | Pure function: `pps = sum(g.qty * g.rate for g in generators) * global_mult` |
| UpgradeSystem | Define upgrade catalogue; apply purchase effects to state | List of `Upgrade` objects with `cost`, `effect`, `purchased` flag |
| PrestigeSystem | Check threshold; compute prestige currency; reset ephemeral state; persist bonus | Formula: `prestige_pts = floor(sqrt(total_earned / THRESHOLD))`; keep `prestige_bonus` across reset |
| Renderer | Build display string from current state; clear + reprint on each tick | `os.system('cls'/'clear')` then `print()`; or `sys.stdout.write('\033[H\033[J')` with ANSI |
| SaveManager | Serialize GameState to JSON on exit; deserialize on launch | `json.dump` / `json.load` with `atexit` or `signal` hook for auto-save |

---

## Recommended Project Structure

```
spaceinvader/
├── game.py          # Entry point: main(), game loop, atexit save hook
├── state.py         # GameState dataclass — all mutable data, no logic
├── engine.py        # Resource accumulation, tick calculations
├── upgrades.py      # Upgrade & Generator catalogue definitions
├── prestige.py      # Prestige threshold check, reset logic, bonus calc
├── input_handler.py # Cross-platform non-blocking keyboard polling
├── renderer.py      # Build and print the terminal UI each frame
└── save_manager.py  # JSON save/load, file path resolution
```

### Structure Rationale

- **game.py:** Thin orchestrator — imports all modules, runs the loop. Easy entry point with `python game.py`.
- **state.py:** Pure data, no methods with side effects. Makes save/load trivial (state in, state out).
- **engine.py:** All math in one place. Isolated so you can unit-test accumulation without a display.
- **upgrades.py:** Data-driven catalogue makes adding new generators/upgrades a one-line change.
- **input_handler.py:** Platform branch lives here only. The rest of the code calls `get_input()` without knowing the OS.
- **renderer.py:** All print logic isolated. Swap render strategy (ANSI vs `os.system` clear) without touching game logic.
- **save_manager.py:** JSON I/O in one place. Prevents save-format drift across the codebase.

---

## Architectural Patterns

### Pattern 1: Fixed-Timestep Simple Loop (Recommended)

**What:** A `while True:` loop with a fixed `time.sleep(TICK)` at the end of each iteration. All updates are multiplied by the elapsed tick duration.

**When to use:** Always — for a stdlib-only terminal game this is the correct approach. No threads, no async, no complexity.

**Trade-offs:** Slightly imprecise timing under load (rare for this use case). Extremely easy to understand, debug, and extend.

**Example:**
```python
import time

TICK = 0.1  # seconds (10 updates/second)

def main():
    state = load_or_init()
    while state.running:
        key = get_input()          # non-blocking, returns None if no key
        handle_input(state, key)
        update(state, TICK)        # accumulate points, check unlocks
        render(state)              # clear + print
        time.sleep(TICK)
    save(state)
```

### Pattern 2: Delta-Time Resource Accumulation

**What:** Resources are accumulated each tick by `delta_time * points_per_second`, not by a fixed amount. This keeps production accurate regardless of tick rate.

**When to use:** Always — ensures production is consistent if the loop ever runs slower than expected.

**Trade-offs:** None for this scale. Essential for correctness.

**Example:**
```python
def update(state, delta):
    pps = compute_pps(state)                   # generators * multipliers
    state.points += pps * delta                # delta = TICK seconds
    state.total_earned += pps * delta          # for prestige threshold
```

### Pattern 3: Exponential Cost Scaling

**What:** Each generator type uses `cost = base_cost * growth_rate ^ quantity_owned`. Standard across all incremental games. Growth rate typically 1.07–1.15.

**When to use:** All generators and purchasable upgrades.

**Trade-offs:** Easy to implement; requires floating-point math for large numbers (Python handles big ints natively, use `int()`).

**Example:**
```python
def generator_cost(generator):
    return int(generator.base_cost * (generator.growth_rate ** generator.qty))
```

### Pattern 4: Cross-Platform Non-Blocking Input

**What:** Platform detection at import time selects the correct input backend. The rest of the code calls `get_input()` which returns a character or `None`.

**When to use:** Any terminal game targeting Windows + Linux without external dependencies.

**Trade-offs:** More code than using curses alone, but curses is not available on standard Windows Python without `pip install windows-curses` (which violates the stdlib-only constraint).

**Example:**
```python
import sys

if sys.platform == 'win32':
    import msvcrt
    def get_input():
        return msvcrt.getch().decode('utf-8') if msvcrt.kbhit() else None
else:
    import sys, tty, termios, select
    def get_input():
        if select.select([sys.stdin], [], [], 0)[0]:
            fd = sys.stdin.fileno()
            old = termios.tcgetattr(fd)
            try:
                tty.setraw(fd)
                return sys.stdin.read(1)
            finally:
                termios.tcsetattr(fd, termios.TCSADRAIN, old)
        return None
```

### Pattern 5: Prestige Reset with Persistent Bonus

**What:** When `total_earned` exceeds the prestige threshold, the player can trigger prestige: all ephemeral state (points, generators, purchased upgrades) resets; `prestige_count` and `prestige_bonus` persist. The bonus is typically a percentage multiplier on all production.

**When to use:** After core loop is working. Prestige is a loop-extension mechanic, not core infrastructure.

**Trade-offs:** Requires careful definition of what state is "ephemeral" vs "persistent" in the save schema.

**Example:**
```python
PRESTIGE_THRESHOLD = 1_000_000

def can_prestige(state):
    return state.total_earned >= PRESTIGE_THRESHOLD

def do_prestige(state):
    bonus_earned = int(state.total_earned / PRESTIGE_THRESHOLD) ** 0.5
    state.prestige_bonus += bonus_earned
    # Reset ephemeral fields
    state.points = 0
    state.total_earned = 0
    state.generators = initial_generators()
    state.upgrades_purchased = []
    # prestige_count and prestige_bonus are NOT reset
    state.prestige_count += 1
```

---

## Data Flow

### Per-Tick Flow

```
[Keyboard]
    │
    ▼ get_input() — non-blocking poll
[InputHandler] → character or None
    │
    ▼ handle_input(state, key)
[GameState] ← mutated (buy generator, trigger prestige, quit)
    │
    ▼ update(state, TICK)
[ResourceEngine] → state.points += pps * delta
                   state.total_earned += pps * delta
    │
    ▼ render(state)
[Renderer] → clear screen → print formatted state
    │
    ▼ time.sleep(TICK)
[Loop repeats]
```

### Save/Load Flow

```
[Program start]
    ▼
[SaveManager.load()] → read save.json → deserialize → GameState
    ▼
[Game runs...]
    ▼
[atexit / SIGINT / quit key]
    ▼
[SaveManager.save()] → serialize GameState → write save.json
```

### Key Data Flows

1. **Click action:** Key press detected → `state.points += click_value * click_multiplier` → rendered next frame
2. **Generator purchase:** Cost check → deduct points → increment `generator.qty` → `pps` recalculated on next `update()`
3. **Upgrade purchase:** Cost check → deduct points → mark `upgrade.purchased = True` → effect applied to multiplier in `compute_pps()`
4. **Prestige:** Player triggers via key → `do_prestige(state)` → ephemeral fields reset → `prestige_bonus` persists → next tick starts fresh with bonus active
5. **Auto-save on exit:** `atexit.register(save_manager.save)` fires on normal exit; `signal.signal(SIGINT, handler)` fires on Ctrl+C

---

## Game Loop Strategy: Threading vs asyncio vs Simple Loop

**Decision: Use a simple `while True:` loop with `time.sleep(TICK)`. No threads. No asyncio.**

| Approach | Verdict | Reason |
|----------|---------|--------|
| Simple loop + `time.sleep` | **Recommended** | Stdlib only, zero complexity, perfectly adequate for 10Hz game ticks |
| `threading` (background production thread) | Avoid | GIL limits true parallelism; race conditions on `state`; debugging is harder; no benefit here |
| `asyncio` | Avoid | Overkill; all operations are CPU-bound math and terminal I/O, not network I/O; adds complexity without gain |
| `curses` wrapper | Optional | Available on Linux/Mac stdlib; requires `windows-curses` pip install on Windows (violates stdlib constraint) |

The simple loop is correct here because: production ticks at 10Hz is imperceptible delay; input is polled (not event-driven); there are no network calls or blocking I/O operations that would benefit from async.

---

## Terminal Refresh Strategy

**Decision: `os.system('cls' if Windows else 'clear')` for MVP; migrate to ANSI escape sequences if flicker is observed.**

| Method | Flicker | Windows | Linux | Stdlib | Notes |
|--------|---------|---------|-------|--------|-------|
| `os.system('cls'/'clear')` | Possible | Yes | Yes | Yes | Simplest; acceptable for 10Hz refresh |
| ANSI `\033[H\033[J` | Low | Windows 10+ | Yes | Yes | Works in modern Windows Terminal; may fail in old cmd.exe |
| `curses` with `noutrefresh()` / `doupdate()` | None | No (stdlib) | Yes | Partial | Best rendering; needs `windows-curses` pip install |

**Recommended approach for this project (stdlib-only, cross-platform):**
```python
import os, sys

def clear_screen():
    if sys.platform == 'win32':
        os.system('cls')
    else:
        os.system('clear')
```

Or with ANSI (faster, less flicker, works on Windows 10+ Terminal):
```python
def clear_screen():
    sys.stdout.write('\033[H\033[J')
    sys.stdout.flush()
```

---

## Save Schema (JSON)

The save file maps directly to `GameState`. All ephemeral and persistent fields stored together; prestige reset only zeroes the ephemeral fields in memory before next save.

```json
{
  "points": 1240.5,
  "total_earned": 98450.0,
  "prestige_count": 2,
  "prestige_bonus": 1.42,
  "click_value": 1,
  "generators": [
    { "id": "cursor",  "qty": 5,  "base_cost": 10,  "base_rate": 0.1,  "growth_rate": 1.07 },
    { "id": "farm",    "qty": 2,  "base_cost": 100, "base_rate": 0.5,  "growth_rate": 1.07 },
    { "id": "factory", "qty": 0,  "base_cost": 1100,"base_rate": 4.0,  "growth_rate": 1.07 }
  ],
  "upgrades_purchased": ["cursor_boost_1", "click_boost_1"]
}
```

---

## Anti-Patterns

### Anti-Pattern 1: Blocking Input (input() in the Game Loop)

**What people do:** Use `input()` to read keypresses, blocking the loop until Enter is pressed.

**Why it's wrong:** The game freezes; generators cannot accumulate; the idle part of the idle game does not work.

**Do this instead:** Use `msvcrt.kbhit()` on Windows or `select.select()` on POSIX to poll for input without blocking. Never use `input()` in the game loop.

### Anti-Pattern 2: Storing Computed Values in State

**What people do:** Store `points_per_second` directly in the save file or state object and update it on every purchase.

**Why it's wrong:** Derived values drift from truth; bugs cause silent corruption that persists across sessions.

**Do this instead:** Always compute `pps` on each tick from the source data (`generator.qty`, `generator.base_rate`, multipliers). Store only source data in state and save.

### Anti-Pattern 3: Threading for Production Ticks

**What people do:** Run resource accumulation in a background thread to "not block" the UI.

**Why it's wrong:** Python's GIL provides no true parallelism for CPU-bound work; requires locks on shared state; race conditions corrupt `state.points`; increases debugging complexity massively.

**Do this instead:** Update production in the same loop iteration as input and render. A 100ms tick is imperceptible to the player and eliminates all concurrency issues.

### Anti-Pattern 4: Saving Only on Explicit User Action

**What people do:** Add a "press S to save" command; forget to register an exit hook.

**Why it's wrong:** Ctrl+C (most common way to exit a terminal game) bypasses any save logic not registered with `signal` or `atexit`.

**Do this instead:** Register `atexit.register(save)` AND `signal.signal(signal.SIGINT, save_and_exit)` at startup. The player should never lose progress.

### Anti-Pattern 5: Hardcoding Generator/Upgrade Data in Game Logic

**What people do:** Scatter generator definitions across game.py with if/elif chains.

**Why it's wrong:** Adding a new generator type requires editing multiple places; balance tuning is buried in logic.

**Do this instead:** Define all generators and upgrades as data structures in `upgrades.py`. Game logic reads the catalogue; adding content requires only appending to the list.

---

## Component Boundaries (What Talks to What)

| From | To | Communication | Notes |
|------|----|--------------|-------|
| `game.py` | `input_handler` | Direct call: `get_input()` | Returns `str \| None` |
| `game.py` | `engine` | Direct call: `update(state, delta)` | Mutates `state` in place |
| `game.py` | `renderer` | Direct call: `render(state)` | Read-only view of state |
| `game.py` | `save_manager` | Direct call on start/exit | `load() → state`, `save(state) → None` |
| `engine` | `state` | Read + write | Accumulates resources, checks upgrade effects |
| `engine` | `upgrades` | Read-only | Reads catalogue to compute multipliers |
| `prestige` | `state` | Read + write | Checks threshold, resets ephemeral fields |
| `renderer` | `state` | Read-only | Never mutates state |
| `save_manager` | `state` | Serialize/deserialize | Converts `GameState` to/from dict |

---

## Suggested Build Order

Dependencies flow from bottom to top. Build in this order:

1. **`state.py`** — Define `GameState` dataclass. No dependencies. Everything else depends on this.
2. **`upgrades.py`** — Define `Generator` and `Upgrade` data structures and initial catalogue. No dependencies.
3. **`save_manager.py`** — JSON serialize/deserialize `GameState`. Depends on `state.py`.
4. **`engine.py`** — Resource accumulation, `compute_pps()`, purchase validation. Depends on `state.py` and `upgrades.py`.
5. **`input_handler.py`** — Cross-platform `get_input()`. Stdlib only; no project dependencies.
6. **`renderer.py`** — Build and print display string. Depends on `state.py` only.
7. **`game.py`** — Wire all modules into the main loop with `atexit`/`SIGINT` save hooks. Depends on everything.
8. **`prestige.py`** — Add after core loop is working. Depends on `state.py` and `engine.py`.

This order ensures each piece is independently testable before being integrated. The game is playable (without prestige) after step 7; prestige adds the long-term loop in step 8.

---

## Sources

- Python `curses` official docs: [https://docs.python.org/3/library/curses.html](https://docs.python.org/3/library/curses.html) — HIGH confidence (official)
- Python Curses HOWTO: [https://docs.python.org/3/howto/curses.html](https://docs.python.org/3/howto/curses.html) — HIGH confidence (official)
- Python `msvcrt` official docs: [https://docs.python.org/3/library/msvcrt.html](https://docs.python.org/3/library/msvcrt.html) — HIGH confidence (official)
- The Math of Idle Games Part I (Kongregate/GDC): [https://www.gamedeveloper.com/design/the-math-of-idle-games-part-i](https://www.gamedeveloper.com/design/the-math-of-idle-games-part-i) — MEDIUM confidence (authoritative industry source)
- Incremental Game Wikipedia: [https://en.wikipedia.org/wiki/Incremental_game](https://en.wikipedia.org/wiki/Incremental_game) — MEDIUM confidence
- Clicker Game Architecture (Medium/Tommcfly): [https://medium.com/@tommcfly2025/clicker-games-a-technical-exploration-of-incremental-system-architecture-b6d842e6963e](https://medium.com/@tommcfly2025/clicker-games-a-technical-exploration-of-incremental-system-architecture-b6d842e6963e) — LOW confidence (WebSearch only, 403 on fetch)
- Python asyncio vs threading (JetBrains): [https://blog.jetbrains.com/pycharm/2025/06/concurrency-in-async-await-and-threading/](https://blog.jetbrains.com/pycharm/2025/06/concurrency-in-async-await-and-threading/) — MEDIUM confidence
- windows-curses PyPI: [https://pypi.org/project/windows-curses/](https://pypi.org/project/windows-curses/) — MEDIUM confidence (not actively maintained; requires pip install — excluded from stdlib-only design)
- Incremental game web template (nullnotes.com): [https://nullnotes.com/web/clicker-game-template/](https://nullnotes.com/web/clicker-game-template/) — MEDIUM confidence (JS context, patterns generalize)

---
*Architecture research for: Python terminal idle clicker game*
*Researched: 2026-02-20*
