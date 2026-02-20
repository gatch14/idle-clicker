# Phase 1: Core Loop - Research

**Researched:** 2026-02-20
**Domain:** Python terminal rendering (ANSI), cross-platform non-blocking input, game loop timing, number formatting
**Confidence:** HIGH

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- Terminal layout: Minimal display — only "Points: X" and "Points/sec: Y"
- Stats are centered both vertically and horizontally in the terminal
- Plain label style: "Points: 1.5K" and "Points/sec: 0.0"
- Points/sec always shows one decimal place (even at zero: "0.0")
- Points display with 1 decimal when abbreviated (e.g. "1.5K"), raw integer below 1000
- One blank line separates the stats block from the hint bar
- Single footer line: "[SPACE] Click  [Q] Quit"
- SPACE bar is the click key
- Clicking gives immediate counter update — no flash or "+1" indicator
- 1 point per click (flat value for Phase 1; upgrades change this in Phase 3)
- Only SPACE and Q are active keys; all other keypresses are ignored

### Claude's Discretion
- Number abbreviation thresholds (e.g. exactly at 1000 -> "1.0K")
- Terminal refresh rate / game loop tick speed
- Flicker-free rendering technique (ANSI escape sequences, curses, etc.)
- How centering is calculated for different terminal sizes

### Deferred Ideas (OUT OF SCOPE)
- None — discussion stayed within phase scope
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|-----------------|
| CORE-01 | User can press a key to earn points (click mechanic) | Non-blocking input via msvcrt/termios; SPACE key detection; immediate point increment |
| CORE-02 | User sees current points total displayed in real time | Render loop with cursor-home overwrite; number formatting function |
| CORE-03 | User sees current points/sec production rate in real time | Game state struct holds pts_per_sec (0 in Phase 1); displayed each render tick |
| CORE-04 | Large numbers formatted with K/M/B/T suffixes | Custom format_number() function using integer thresholds; no pip required |
| CORE-05 | Terminal refreshes dynamically without requiring user input and without visible flicker | ANSI cursor-home + overwrite technique; alternate screen buffer; stdout flush; Windows VT enable |
</phase_requirements>

---

## Summary

Phase 1 builds a pure-Python terminal game with zero external dependencies. The core technical challenge is running a real-time loop that reads keyboard input without blocking, updates game state, and redraws the screen without flicker — all on both Windows and Linux/Mac using only the standard library.

The standard approach for flicker-free terminal rendering without curses is: enter the alternate screen buffer on startup, move the cursor home (`\x1b[H`) each tick, then overwrite each line in place. This avoids the flash caused by clearing and repainting. On Windows, ANSI sequences require enabling Virtual Terminal Processing via ctypes before use. The game loop uses `time.perf_counter()` for precise timing with a fixed tick interval of 20 Hz (50 ms), which is responsive enough for a clicker game while keeping CPU usage minimal.

Cross-platform non-blocking keyboard input uses `msvcrt.kbhit()` + `msvcrt.getch()` on Windows and `termios` + `select()` on POSIX. Both are stdlib-only. The number formatter is a short hand-rolled function (6 lines) that covers the K/M/B/T thresholds — no library is appropriate here since the project is pip-install-free.

**Primary recommendation:** Use alternate screen buffer + cursor-home overwrite for rendering; ctypes VT enable on Windows; msvcrt/termios for input; `time.perf_counter()` game loop at 20 Hz; hand-rolled `format_number()`.

---

## Standard Stack

### Core
| Library | Version | Purpose | Why Standard |
|---------|---------|---------|--------------|
| `sys` | stdlib | `sys.stdout.write()`, `sys.stdout.flush()`, TTY check | Direct terminal output without buffering surprises |
| `os` | stdlib | `os.name` for platform detection | Cross-platform branching |
| `shutil` | stdlib | `shutil.get_terminal_size()` for centering | Handles fallback (80x24) gracefully, added Python 3.3 |
| `time` | stdlib | `time.perf_counter()`, `time.sleep()` | High-resolution monotonic clock for game loop |
| `msvcrt` | stdlib (Windows only) | `kbhit()`, `getch()` — non-blocking keyboard input | Only stdlib option for Windows non-blocking input |
| `termios` | stdlib (POSIX only) | Set terminal to raw/cbreak mode for non-blocking input | Standard POSIX terminal control |
| `select` | stdlib (POSIX only) | `select.select()` to poll stdin without blocking | Pairs with termios for non-blocking POSIX input |
| `ctypes` | stdlib (Windows only) | Call `SetConsoleMode` to enable ANSI/VT processing | Required for reliable ANSI on Windows; `os.system('')` is unreliable |
| `signal` | stdlib | Handle SIGINT for clean terminal restore on Ctrl+C | Guarantees termios cleanup even on interrupt |
| `atexit` | stdlib | Register cleanup on normal exit | Belt-and-suspenders terminal restore |

### Supporting
| Library | Version | Purpose | When to Use |
|---------|---------|---------|-------------|
| None needed | — | — | No external libraries; all needs met by stdlib |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| ANSI direct + ctypes | `curses` | curses is unavailable on Windows without external package; ANSI is cross-platform |
| ANSI direct + ctypes | `colorama` | colorama requires pip install; breaks zero-dependency constraint |
| Hand-rolled `format_number()` | `humanize`, `millify`, `numerize` | All require pip install; the hand-rolled version is 6 lines |
| `time.perf_counter()` | `pygame.time.Clock` | pygame requires pip install |
| `msvcrt` + `termios` | `keyboard`, `pynput` | Both require pip install |

**Installation:** No installation required. All dependencies are Python stdlib.

---

## Architecture Patterns

### Recommended Project Structure
```
spaceinvader/
├── game.py              # Entry point: main(), setup, teardown, game loop
├── state.py             # GameState dataclass: points (int), pts_per_sec (float)
├── input.py             # Cross-platform KBHit class (msvcrt / termios+select)
├── renderer.py          # Terminal rendering: setup, render(), cleanup
└── utils.py             # format_number(), center_block()
```

### Pattern 1: Fixed-Tick Game Loop

**What:** The main loop runs at a fixed interval (20 Hz). Each tick: drain input, update state, render.
**When to use:** Always. Separates timing concerns from logic and rendering.

```python
# Source: https://andreleite.com/posts/2025/game-loop/fixed-timestep-game-loop/
import time

TICK_INTERVAL = 0.05  # 20 Hz — 50 ms per tick

def run(state, kb, renderer):
    last_tick = time.perf_counter()
    while state.running:
        # --- Input ---
        while kb.kbhit():
            ch = kb.getch()
            if ch == ' ':
                state.points += 1
            elif ch in ('q', 'Q'):
                state.running = False

        # --- Tick gate ---
        now = time.perf_counter()
        elapsed = now - last_tick
        if elapsed >= TICK_INTERVAL:
            last_tick = now
            # --- Update (Phase 1: nothing to tick; pts/sec = 0) ---
            # --- Render ---
            renderer.render(state)

        # Sleep remainder to yield CPU
        time.sleep(max(0, TICK_INTERVAL - (time.perf_counter() - last_tick)))
```

**Why 20 Hz:** For a terminal idle game, 20 Hz (50 ms refresh) is indistinguishable from 60 Hz to a human. It keeps CPU at ~0% between ticks.

### Pattern 2: Alternate Screen Buffer + Cursor-Home Overwrite

**What:** On start, switch to the alternate screen buffer (preserves user's scrollback). Each frame, move cursor to home and overwrite lines. On exit, restore original screen.
**When to use:** Always for full-screen terminal apps. Prevents scroll pollution and flicker.

```python
# Source: https://gist.github.com/fnky/458719343aabd01cfb17a3a4f7296797
# Source: https://learn.microsoft.com/en-us/windows/console/console-virtual-terminal-sequences

HIDE_CURSOR  = '\x1b[?25l'
SHOW_CURSOR  = '\x1b[?25h'
ALT_ENTER    = '\x1b[?1049h'   # Enter alternate screen buffer
ALT_EXIT     = '\x1b[?1049l'   # Exit alternate screen buffer (restores original)
CURSOR_HOME  = '\x1b[H'        # Move cursor to row 1, col 1
CLEAR_LINE   = '\x1b[2K'       # Erase entire current line (cursor stays)

def setup():
    enable_windows_ansi()  # no-op on POSIX
    sys.stdout.write(ALT_ENTER + HIDE_CURSOR)
    sys.stdout.flush()

def cleanup():
    sys.stdout.write(SHOW_CURSOR + ALT_EXIT)
    sys.stdout.flush()

def render(state):
    cols, rows = shutil.get_terminal_size(fallback=(80, 24))
    lines = build_display_lines(state, cols, rows)
    # Move home and overwrite — no clear needed, no flicker
    out = CURSOR_HOME + ''.join(lines)
    sys.stdout.write(out)
    sys.stdout.flush()
```

### Pattern 3: Windows ANSI Enable via ctypes

**What:** Enable `ENABLE_VIRTUAL_TERMINAL_PROCESSING` (0x0004) on the stdout handle before any ANSI writes.
**When to use:** On Windows. Must be called before the first ANSI escape is written.

```python
# Source: https://learn.microsoft.com/en-us/windows/console/setconsolemode
import ctypes
import os

def enable_windows_ansi():
    if os.name != 'nt':
        return
    kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
    STD_OUTPUT_HANDLE = -11
    ENABLE_VIRTUAL_TERMINAL_PROCESSING = 0x0004
    handle = kernel32.GetStdHandle(STD_OUTPUT_HANDLE)
    mode = ctypes.c_ulong()
    if kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
        kernel32.SetConsoleMode(handle, mode.value | ENABLE_VIRTUAL_TERMINAL_PROCESSING)
```

**Do not** rely on `os.system('')` — it is an undocumented side effect that has been flagged as unreliable across Python versions and CMD.exe configurations.

### Pattern 4: Cross-Platform Non-Blocking Input (KBHit)

**What:** A class that polls for keyboard input without blocking. Windows uses `msvcrt`; POSIX uses `termios` + `select`.
**When to use:** The entire game — the loop must never block waiting for input.

```python
# Source: https://gist.github.com/michelbl/efda48b19d3e587685e3441a74457024
import os, sys, atexit

if os.name == 'nt':
    import msvcrt
else:
    import termios, tty
    from select import select

class KBHit:
    def __init__(self):
        if os.name != 'nt':
            self.fd = sys.stdin.fileno()
            self._old = termios.tcgetattr(self.fd)
            tty.setcbreak(self.fd)   # disable line buffering + echo
            atexit.register(self._restore)

    def _restore(self):
        if os.name != 'nt':
            termios.tcsetattr(self.fd, termios.TCSAFLUSH, self._old)

    def kbhit(self):
        if os.name == 'nt':
            return msvcrt.kbhit()
        dr, _, _ = select([sys.stdin], [], [], 0)
        return bool(dr)

    def getch(self):
        if os.name == 'nt':
            ch = msvcrt.getch()
            return ch.decode('utf-8', errors='ignore')
        return sys.stdin.read(1)
```

**POSIX cleanup is critical:** If `termios` settings are not restored on exit, the user's terminal is left in raw mode (no echo, no line buffering) — effectively broken until they run `reset`.

### Pattern 5: Number Formatter

**What:** Convert a raw integer (stored as `int`) to K/M/B/T abbreviated string with 1 decimal.
**When to use:** Always for CORE-04 display.

```python
def format_number(n: int) -> str:
    """Return human-readable abbreviated number. Below 1000: raw int."""
    if n < 1_000:
        return str(n)
    for threshold, suffix in [(1_000_000_000_000, 'T'),
                               (1_000_000_000, 'B'),
                               (1_000_000, 'M'),
                               (1_000, 'K')]:
        if n >= threshold:
            return f'{n / threshold:.1f}{suffix}'
    return str(n)  # unreachable
```

**Threshold decision (Claude's Discretion):** At exactly 1000, display "1.0K". At 999, display "999". This aligns with the user spec example "1.5K".

### Pattern 6: Vertical + Horizontal Centering

**What:** Calculate row offset for vertical center; use `str.center(cols)` for horizontal.
**When to use:** Every render call; terminal size may change between ticks.

```python
import shutil

def build_display_lines(state, cols, rows):
    """Return list of lines that center the stats block in the terminal."""
    pts_str  = format_number(state.points)
    pps_str  = f'{state.pts_per_sec:.1f}'
    line1    = f'Points: {pts_str}'
    line2    = f'Points/sec: {pps_str}'
    footer   = '[SPACE] Click  [Q] Quit'
    # Content block: line1, line2, blank, footer = 4 lines
    content_height = 4
    top_pad = max(0, (rows - content_height) // 2)
    lines = ['\n'] * top_pad
    lines.append(line1.center(cols) + '\n')
    lines.append(line2.center(cols) + '\n')
    lines.append('\n')                       # blank separator
    lines.append(footer.center(cols))        # no trailing newline on last line
    return lines
```

### Anti-Patterns to Avoid

- **Using `curses`:** Not in Windows stdlib. `import curses` fails on stock Windows Python.
- **Using `os.system('cls')` or `os.system('clear')`:** Flickers severely. Launches a subprocess. Use cursor-home overwrite instead.
- **Using `print()` for ANSI sequences:** `print()` adds newlines automatically; use `sys.stdout.write()` + `flush()` for precise control.
- **Blocking on `input()`:** Halts the entire game loop. Never call `input()` or `sys.stdin.read()` without confirming input is available via `kbhit()`.
- **Storing points as float:** Float precision cliff at 10^15+. Store as `int`; only format to float string at display time.
- **Skipping terminal restore:** Leaving termios in raw mode or staying in alternate buffer is a user-visible bug. Always use try/finally + atexit + signal handler.

---

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Terminal size detection | Custom ANSI query (`ESC[6n`) | `shutil.get_terminal_size()` | Stdlib; handles fallback (80x24); works when stdout is not a TTY |
| Windows VT enable | Registry hack, colorama | ctypes `SetConsoleMode` | Official Windows API; no pip; handles graceful degradation |
| POSIX raw mode | Direct termios flag manipulation | `tty.setcbreak()` | Single stdlib call; sets the correct flag combination |
| Game timing | `time.sleep(fixed)` without compensation | `time.perf_counter()` accumulator pattern | `time.sleep()` oversleeps; accumulator corrects drift over time |

**Key insight:** The number formatter is a genuine hand-roll because every formatting library requires pip install. Everything else can delegate to stdlib.

---

## Common Pitfalls

### Pitfall 1: Terminal Left Broken After Crash (POSIX)

**What goes wrong:** Game crashes mid-run. `termios` raw mode stays active. User's terminal shows no echo, no Enter-to-submit. Looks like the terminal is frozen.
**Why it happens:** `termios.tcsetattr()` changes the OS-level terminal driver. Python exceptions skip cleanup code unless it's in `finally` or `atexit`.
**How to avoid:** Register cleanup in THREE places: `try/finally` in main, `atexit.register()` in KBHit init, and `signal.signal(signal.SIGINT, handler)` for Ctrl+C. All three are needed because SIGINT on POSIX does not trigger atexit by default.
**Warning signs:** After running the game, shell commands don't echo input.

### Pitfall 2: Cursor Visible During Render (Flicker)

**What goes wrong:** Cursor is visible during the render pass. It jumps around the screen each frame, appearing as a flash.
**Why it happens:** ANSI cursor-home moves the cursor; each subsequent write moves it line by line. If cursor is visible, users see this motion.
**How to avoid:** Hide cursor (`\x1b[?25l`) on startup; restore it (`\x1b[?25h`) on exit.
**Warning signs:** Blinking cursor artifact visible in top-left or mid-screen during play.

### Pitfall 3: ANSI Not Working on Windows CMD.exe

**What goes wrong:** Escape sequences appear as literal text: `[?1049h`, `[2K`, etc.
**Why it happens:** Windows Console Host (conhost.exe) does not enable VT processing by default. `ENABLE_VIRTUAL_TERMINAL_PROCESSING` must be set explicitly.
**How to avoid:** Call `enable_windows_ansi()` via ctypes before any ANSI writes. Check return value; if `SetConsoleMode` fails, fall back gracefully (run without ANSI or print an error).
**Warning signs:** Garbled escape code text visible on Windows CMD.

### Pitfall 4: Game Loop Blocks on Input

**What goes wrong:** The loop hangs waiting for a keypress. Points/sec never updates. Screen freezes.
**Why it happens:** Calling `sys.stdin.read()` or `input()` without checking `kbhit()` first. Both block until Enter is pressed.
**How to avoid:** Always gate reads on `kbhit()`. Never call blocking read in the game loop.
**Warning signs:** Game only advances when user presses a key.

### Pitfall 5: Render Overwrites Wrong Number of Lines

**What goes wrong:** Old content from a previous terminal size "bleeds through" below the new content after the terminal is resized to be smaller.
**Why it happens:** Cursor-home + overwrite does not clear lines not covered by the new render. Lines below the content block retain old text.
**How to avoid:** After each render, clear from cursor to end of screen: `sys.stdout.write('\x1b[J')` (erase from cursor to end of display). Alternatively, pad every line to terminal width.
**Warning signs:** Ghost text visible after terminal resize.

### Pitfall 6: `time.sleep()` Drift Accumulates

**What goes wrong:** The game loop runs slower and slower over time. Points/sec display drifts from wall-clock reality.
**Why it happens:** `time.sleep(0.05)` sleeps *at least* 50 ms, often 52-55 ms on Windows. Without compensation, each tick is late; over an hour, the loop may run 10-20% slower than expected.
**How to avoid:** Use `time.perf_counter()` to track when the last tick *should* have occurred; sleep only the *remaining* time. (Phase 1 has no pts/sec production, so drift impact is minimal here, but build the pattern correctly from the start.)
**Warning signs:** `time.sleep(TICK_INTERVAL)` unconditionally inside the loop.

---

## Code Examples

Verified patterns from official sources:

### Windows VT Enable (ctypes)
```python
# Source: https://learn.microsoft.com/en-us/windows/console/setconsolemode
# ENABLE_VIRTUAL_TERMINAL_PROCESSING = 0x0004 (confirmed from official docs)
import ctypes, os

def enable_windows_ansi():
    if os.name != 'nt':
        return True
    kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
    handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
    mode = ctypes.c_ulong()
    if not kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
        return False
    return bool(kernel32.SetConsoleMode(handle, mode.value | 0x0004))
```

### POSIX Non-Blocking Setup
```python
# Source: https://gist.github.com/michelbl/efda48b19d3e587685e3441a74457024
import sys, termios, tty, atexit
from select import select

fd = sys.stdin.fileno()
old_settings = termios.tcgetattr(fd)
tty.setcbreak(fd)  # raw char-at-a-time, no echo, no line buffering
atexit.register(lambda: termios.tcsetattr(fd, termios.TCSAFLUSH, old_settings))

def kbhit():
    dr, _, _ = select([sys.stdin], [], [], 0)
    return bool(dr)
```

### Render Frame (ANSI)
```python
# Source: https://gist.github.com/fnky/458719343aabd01cfb17a3a4f7296797
import sys, shutil

def render(state):
    cols, rows = shutil.get_terminal_size(fallback=(80, 24))
    content = build_display_lines(state, cols, rows)
    # Move to home, write content, clear remainder of screen
    sys.stdout.write('\x1b[H' + content + '\x1b[J')
    sys.stdout.flush()
```

### Number Formatter
```python
def format_number(n: int) -> str:
    if n < 1_000:
        return str(n)
    for threshold, suffix in [
        (1_000_000_000_000, 'T'),
        (1_000_000_000,     'B'),
        (1_000_000,         'M'),
        (1_000,             'K'),
    ]:
        if n >= threshold:
            return f'{n / threshold:.1f}{suffix}'
    return str(n)
```

### Startup / Teardown
```python
import sys, signal

def startup():
    enable_windows_ansi()
    sys.stdout.write('\x1b[?1049h')   # enter alternate screen
    sys.stdout.write('\x1b[?25l')     # hide cursor
    sys.stdout.flush()

def teardown():
    sys.stdout.write('\x1b[?25h')     # show cursor
    sys.stdout.write('\x1b[?1049l')  # exit alternate screen (restores original)
    sys.stdout.flush()

# Register teardown everywhere it can be reached
import atexit
atexit.register(teardown)
signal.signal(signal.SIGINT, lambda *_: (teardown(), sys.exit(0)))
```

---

## State of the Art

| Old Approach | Current Approach | When Changed | Impact |
|--------------|------------------|--------------|--------|
| `os.system('cls')` / `os.system('clear')` | Cursor-home overwrite (`\x1b[H`) | ~2010s (ANSI widespread) | Eliminates flicker; no subprocess |
| `curses` for terminal games | ANSI direct + stdlib | curses always Windows-unavailable | Truly cross-platform stdlib-only |
| `colorama` for Windows ANSI | ctypes `SetConsoleMode` | Windows 10 1511 (2015) | No pip required |
| `input()` / blocking reads | `msvcrt.kbhit()` / `termios+select` | Always available | Non-blocking game loop |
| `time.time()` for timing | `time.perf_counter()` | Python 3.3 | Monotonic, high-resolution |

**Deprecated/outdated:**
- `curses` for this project: Windows stdlib does not include it. Even if installed separately, it is unnecessary complexity given ANSI coverage.
- `os.system('')` trick for ANSI: Undocumented side-effect. Use ctypes `SetConsoleMode` instead.

---

## Open Questions

1. **Windows Terminal vs CMD.exe behavior difference**
   - What we know: Windows Terminal (conhost v2) enables VT processing by default; legacy CMD.exe does not. The ctypes approach handles both.
   - What's unclear: Behavior in edge cases like Git Bash on Windows, MSYS2, or PowerShell — these may have different VT state.
   - Recommendation: The ctypes code gracefully no-ops if `SetConsoleMode` fails. Ship it; test manually on CMD.exe.

2. **SIGTERM cleanup on Windows**
   - What we know: On Windows, `signal.SIGINT` works; `signal.SIGTERM` is not reliably sent to Python processes by the OS.
   - What's unclear: Whether there are common Windows scenarios where the game process is killed without triggering atexit.
   - Recommendation: `atexit` + `SIGINT` handler is sufficient for Phase 1. Add SIGTERM handling only if user reports issues.

3. **Alternate screen buffer support on all Windows terminals**
   - What we know: Windows Terminal and modern ConEmu support `\x1b[?1049h`. Legacy CMD.exe with stock conhost may not.
   - What's unclear: Exact conhost version cutoff for alternate buffer support.
   - Recommendation: Try alternate buffer; if it misbehaves on old CMD, fall back to clear-and-redraw with `\x1b[2J\x1b[H`.

---

## Sources

### Primary (HIGH confidence)
- https://learn.microsoft.com/en-us/windows/console/setconsolemode — `ENABLE_VIRTUAL_TERMINAL_PROCESSING = 0x0004` confirmed; SetConsoleMode pattern
- https://learn.microsoft.com/en-us/windows/console/console-virtual-terminal-sequences — Full ANSI sequence reference; alternate buffer (`\x1b[?1049h`); cursor hide/show; confirmed Windows support
- https://docs.python.org/3/library/msvcrt.html — `kbhit()`, `getch()` signatures and behavior; special key handling
- https://docs.python.org/3/library/shutil.html#shutil.get_terminal_size — `shutil.get_terminal_size(fallback=(80,24))`; Python 3.3+; prefers env vars COLUMNS/LINES then `os.get_terminal_size()`

### Secondary (MEDIUM confidence)
- https://gist.github.com/fnky/458719343aabd01cfb17a3a4f7296797 — ANSI escape sequence cheatsheet; verified against official Microsoft docs
- https://gist.github.com/michelbl/efda48b19d3e587685e3441a74457024 — KBHit cross-platform class; verified by cross-referencing msvcrt docs and termios behavior
- https://www.lihaoyi.com/post/BuildyourownCommandLinewithANSIescapecodes.html — Cursor-home overwrite technique; stdout.flush() requirement

### Tertiary (LOW confidence)
- https://andreleite.com/posts/2025/game-loop/fixed-timestep-game-loop/ — Fixed timestep game loop pattern; tick rate guidance

---

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — all libraries are Python stdlib; confirmed from official docs
- Architecture: HIGH — ANSI sequences and patterns confirmed from Microsoft official docs and established Python stdlib docs
- Pitfalls: MEDIUM — termios cleanup pitfall is well-documented; Windows-specific pitfalls confirmed from official sources; SIGTERM gap is LOW (inferred, not verified)

**Research date:** 2026-02-20
**Valid until:** 2026-08-20 (stdlib is stable; Python 3.x ANSI/terminal behavior does not change rapidly)
