# Stack Research

**Domain:** Python terminal idle clicker game (stdlib only, cross-platform)
**Researched:** 2026-02-20
**Confidence:** HIGH

## Recommended Stack

### Core Technologies

| Technology | Version | Purpose | Why Recommended |
|------------|---------|---------|-----------------|
| Python 3.x stdlib | 3.8+ | Entire runtime | Constraint from PROJECT.md: no pip installs, runs with `python game.py` |
| `curses` (stdlib) | built-in | Full-screen terminal UI: clear, position, draw, input | The only stdlib option for flicker-free, position-aware terminal rendering on Linux/Mac. Unavailable on Windows without workaround — see Windows section below |
| `threading` (stdlib) | built-in | Background game tick loop | Releases the GIL during `time.sleep()`, so the render loop and tick loop run concurrently without busy-waiting. Daemon thread pattern keeps exit clean |
| `time` (stdlib) | built-in | Tick pacing, elapsed time calculation | `time.sleep(1)` in tick thread; `time.time()` for delta-time calculations |
| `json` (stdlib) | built-in | Save/load game state | Human-readable, no schema, trivially maps Python dicts. Portable across OS |
| `atexit` (stdlib) | built-in | Save on normal exit | Registered handler runs on `sys.exit()`, end-of-script, uncaught exceptions |
| `signal` (stdlib) | built-in | Save on Ctrl+C (SIGINT) | `atexit` alone does not fire on unhandled signals; add `signal.signal(signal.SIGINT, handler)` that calls `sys.exit()` to trigger the `atexit` handler |
| `os` (stdlib) | built-in | Cross-platform screen clear fallback | `os.system('cls' if os.name == 'nt' else 'clear')` — used only in the simple-loop fallback path on Windows |
| `msvcrt` (stdlib, Windows-only) | built-in | Non-blocking keyboard input on Windows | `msvcrt.kbhit()` + `msvcrt.getch()` provides non-blocking character reads on Windows when curses is unavailable |

### Supporting Libraries

No external libraries. The constraint "stdlib only" is firm. The table below documents stdlib modules that are optional but useful:

| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| `pathlib` (stdlib) | 3.4+ | Save file path management | Use `Path.home() / ".spaceinvader_save.json"` for a reliable cross-platform save location instead of a relative path |
| `dataclasses` (stdlib) | 3.7+ | Game state model | Optional: reduces boilerplate for GameState; can use plain dict instead for simplicity |
| `typing` (stdlib) | 3.5+ | Type hints | Only needed if you add type annotations; not required at runtime |

### Development Tools

| Tool | Purpose | Notes |
|------|---------|-------|
| Python 3.x | Runtime | No virtual environment needed — stdlib only means no dependency management |
| `python -m py_compile game.py` | Syntax check | Quick validation before running |

---

## The Central Windows Decision

This is the most important architectural decision for this project.

**The problem:** `curses` is not included in the Windows Python distribution. The official Python docs state this explicitly. There is no stdlib workaround — curses simply does not exist as a module on Windows CPython.

**The constraint:** No pip installs allowed. This rules out `windows-curses` (requires `pip install windows-curses`) and every other third-party alternative (`blessed`, `urwid`, `UniCurses`).

**The solution: dual rendering path**

Write a thin abstraction layer that detects the platform at startup and chooses the appropriate renderer:

```python
import sys

def get_renderer():
    if sys.platform == "win32":
        return SimpleRenderer()   # clear-screen loop using os.system('cls')
    else:
        return CursesRenderer()   # curses.wrapper full-screen
```

- **CursesRenderer** (Linux/Mac): Uses `curses.wrapper()`, `stdscr.nodelay(True)`, `stdscr.getch()`, `noutrefresh()` / `doupdate()` for flicker-free rendering.
- **SimpleRenderer** (Windows): Uses `os.system('cls')` + `print()` for redraw, `msvcrt.kbhit()` + `msvcrt.getch()` for non-blocking input. Acceptable flicker at low refresh rate (e.g., 100ms loop).

This is the correct approach for a "runs with `python game.py` on all platforms" constraint. It is more work upfront but the only honest cross-platform stdlib solution.

---

## Refresh Loop Pattern

**Recommended:** Threading-based producer/consumer with a fixed-rate render loop.

```python
import curses, threading, time

stop_event = threading.Event()

def tick_loop(state):
    """Background thread: updates game state every second."""
    while not stop_event.is_set():
        state.apply_tick()
        stop_event.wait(timeout=1.0)  # interruptible sleep

def render_loop(stdscr, state):
    """Main thread: redraws at ~20fps, reads input."""
    curses.curs_set(0)
    stdscr.nodelay(True)
    while True:
        key = stdscr.getch()
        if key == ord('q'):
            stop_event.set()
            break
        elif key == ord(' '):
            state.click()
        stdscr.clear()
        draw(stdscr, state)
        stdscr.noutrefresh()
        curses.doupdate()
        time.sleep(0.05)  # 20 fps cap

def main(stdscr):
    state = load_game()
    t = threading.Thread(target=tick_loop, args=(state,), daemon=True)
    t.start()
    render_loop(stdscr, state)

curses.wrapper(main)
```

Key decisions in this pattern:
- **`stop_event.wait(timeout=1.0)`** instead of `time.sleep(1.0)`: allows the tick thread to exit immediately when the main loop ends, rather than waiting up to 1 second.
- **`daemon=True`**: ensures the tick thread does not prevent process exit if the main thread exits unexpectedly.
- **`noutrefresh()` + `doupdate()`**: batches screen updates, eliminating flicker. Preferred over `refresh()` in a game loop.
- **`stdscr.nodelay(True)`**: makes `getch()` non-blocking; returns `-1` when no key is pressed. Required for the render loop to continue without waiting for input.
- **Render thread = main thread**: `curses.wrapper()` must run on the main thread on some platforms; keep rendering in main and tick logic in a background thread.

---

## Save/Load Pattern

```python
import json, atexit, signal, sys, pathlib

SAVE_FILE = pathlib.Path.home() / ".spaceinvader_save.json"

def save_game(state):
    with open(SAVE_FILE, "w") as f:
        json.dump(state.to_dict(), f, indent=2)

def load_game():
    if SAVE_FILE.exists():
        with open(SAVE_FILE) as f:
            return GameState.from_dict(json.load(f))
    return GameState()

# Register save on exit
def _exit_handler():
    save_game(current_state)

atexit.register(_exit_handler)

# Also catch Ctrl+C
def _sigint_handler(sig, frame):
    sys.exit(0)  # triggers atexit

signal.signal(signal.SIGINT, _sigint_handler)
```

Why `pathlib.Path.home()` for save location: A relative path (`save.json` next to `game.py`) fails if the user launches the game from a different working directory. The home directory is always writable and consistent across platforms.

---

## Alternatives Considered

| Recommended | Alternative | Why Not |
|-------------|-------------|---------|
| `curses` (stdlib) | `blessed` (PyPI) | External dependency — violates the no-pip constraint |
| `curses` (stdlib) | `urwid` (PyPI) | External dependency — violates the no-pip constraint |
| `curses` (stdlib) | `windows-curses` (PyPI) | External dependency — violates the no-pip constraint |
| Dual renderer (curses + clear-screen) | curses only | Curses is absent from Windows stdlib; would break on Windows without pip |
| `threading` + `stop_event` | `asyncio` | asyncio adds complexity without benefit for this scale; threading is simpler and well-understood |
| `threading` + `stop_event` | `multiprocessing` | Massive overkill; shared memory complexity; no benefit for a single-process game |
| `json` | `pickle` | pickle is not human-readable, not safe to load from untrusted files, and harder to debug/edit manually |
| `atexit` + `signal.SIGINT` | `atexit` alone | `atexit` alone does not fire on Ctrl+C unless a signal handler calls `sys.exit()` |
| `pathlib.Path.home()` | relative `save.json` | Relative path breaks if game is launched from a different working directory |

---

## What NOT to Use

| Avoid | Why | Use Instead |
|-------|-----|-------------|
| `blessed` | PyPI dependency; violates project constraint | `curses` + clear-screen fallback |
| `urwid` | PyPI dependency; violates project constraint | `curses` + clear-screen fallback |
| `windows-curses` | PyPI dependency; violates project constraint | `msvcrt` + `os.system('cls')` on Windows |
| `tkinter` | GUI framework; out of scope per PROJECT.md | Terminal-only approach |
| `pygame` | GUI/game engine; out of scope per PROJECT.md | Terminal-only approach |
| `asyncio` for tick loop | Async I/O model doesn't simplify this use case; harder to reason about state mutations | `threading.Thread` with `stop_event` |
| `ANSI escape sequences` for screen clear | Not supported in Windows CMD (legacy); `curses` or `os.system('cls')` are more reliable | `curses` on Linux/Mac, `os.system('cls')` on Windows |
| `input()` for key detection | Blocking; game loop halts waiting for Enter; useless for real-time input | `curses.getch()` with `nodelay(True)` or `msvcrt.kbhit()` |
| `threading.Lock` everywhere | Unnecessary complexity for this scale — Python's GIL provides atomic reads/writes for simple int/float state updates | Direct state mutation is safe for simple types; use Lock only if you store mutable collections that need atomic multi-step operations |

---

## Stack Patterns by Variant

**If running on Linux/Mac:**
- Use `curses.wrapper()` as the entry point
- Use `stdscr.nodelay(True)` + `stdscr.getch()` for non-blocking input
- Use `noutrefresh()` + `doupdate()` for flicker-free rendering

**If running on Windows:**
- Use `os.system('cls')` + `print()` for screen refresh
- Use `msvcrt.kbhit()` + `msvcrt.getch()` for non-blocking input
- Accept minor flicker — refresh rate of ~10fps (100ms sleep) minimizes it

**If targeting both platforms (recommended):**
- Write a `Renderer` base class with `draw()` and `get_input()` methods
- Implement `CursesRenderer` and `SimpleRenderer` subclasses
- Detect platform at startup with `sys.platform == "win32"` and instantiate the appropriate renderer

---

## Version Compatibility

| Module | Minimum Python | Notes |
|--------|---------------|-------|
| `curses` | 3.0 (Linux/Mac only) | Not available on Windows stdlib — this is permanent, not a version issue |
| `threading` | 3.0 | `stop_event = threading.Event()` available since Python 3.1 |
| `pathlib` | 3.4 | Use `pathlib.Path.home()` for save file location |
| `dataclasses` | 3.7 | Optional; use plain dict if targeting Python 3.6 |
| `json` | 3.0 | Stable and unchanged |
| `atexit` | 3.0 | Stable and unchanged |
| `signal` | 3.0 | `signal.SIGINT` available on all platforms |
| `msvcrt` | 3.0 (Windows only) | Windows-specific; not available on Linux/Mac — always guard with `if sys.platform == "win32"` |
| `os` | 3.0 | `os.name == 'nt'` for Windows detection |

**Minimum recommended Python version: 3.7** (for `dataclasses` if used; otherwise 3.4+ for `pathlib`)

---

## Installation

No installation required. This is the entire setup:

```bash
# Verify Python version (3.7+ recommended)
python --version

# Run the game
python game.py
```

No `requirements.txt`, no virtual environment, no pip. This is the core value proposition of the stdlib-only constraint.

---

## Sources

- [Python docs: curses — Terminal handling](https://docs.python.org/3/library/curses.html) — Windows unavailability confirmed (HIGH confidence)
- [Python docs: Curses Programming with Python HOWTO](https://docs.python.org/3/howto/curses.html) — `nodelay`, `noutrefresh`, `doupdate`, `wrapper` patterns (HIGH confidence)
- [Python docs: msvcrt — MS VC++ runtime routines](https://docs.python.org/3/library/msvcrt.html) — `kbhit()`, `getch()` for Windows input (HIGH confidence)
- [Python docs: atexit — Exit handlers](https://docs.python.org/3/library/atexit.html) — exit handler registration (HIGH confidence)
- [Python docs: signal — Asynchronous events](https://docs.python.org/3/library/signal.html) — SIGINT handling (HIGH confidence)
- [windows-curses on PyPI](https://pypi.org/project/windows-curses/) — v2.4.1 released Jan 2025, supports Python 3.6-3.13, requires pip (MEDIUM confidence — noted as "not actively maintained")
- [blessed on PyPI](https://pypi.org/project/blessed/) — cross-platform curses alternative, requires pip (MEDIUM confidence)
- [WebSearch: GIL and time.sleep threading](https://realpython.com/python-gil/) — GIL released during `time.sleep()`, threading appropriate for I/O-bound game tick (MEDIUM confidence)

---
*Stack research for: Python terminal idle clicker game (stdlib only, cross-platform)*
*Researched: 2026-02-20*
