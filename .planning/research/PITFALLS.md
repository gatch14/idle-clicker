# Pitfalls Research

**Domain:** Python terminal idle clicker game (stdlib only, Windows + Linux/Mac)
**Researched:** 2026-02-20
**Confidence:** MEDIUM — Core pitfalls from multiple cross-verified sources; game-specific balance items are LOW confidence (limited Python terminal idle game post-mortems exist)

---

## Critical Pitfalls

### Pitfall 1: Windows curses Incompatibility

**What goes wrong:**
`curses` is in Python's standard library but the underlying C module (`_curses`) is not shipped with the Windows CPython distribution. Any `import curses` on Windows immediately throws `ModuleNotFoundError`. The fix (`windows-curses` on PyPI) violates the project's stdlib-only constraint. The project therefore cannot use curses at all on Windows without breaking its own requirements.

**Why it happens:**
Developers test on Linux/Mac where curses works fine, then discover the breakage when someone runs the game on Windows. The Python docs present curses as stdlib, which is technically true but misleading — the Windows build omits it by design.

**How to avoid:**
Commit to the alternative from day one: build the terminal UI using raw ANSI escape codes via `sys.stdout.write()`. ANSI/VT100 support is available natively on Windows 10+ (build 1511+) and can be activated programmatically in Python with `os.system('')` or by calling `SetConsoleMode` via `ctypes`. Do not write a single line of `import curses`.

**Warning signs:**
- Any tutorial or reference in development notes that mentions `curses.initscr()` or `curses.wrapper()`
- A working game on the developer's Linux machine that has never been tested on Windows

**Phase to address:**
Phase 1 (game loop skeleton / terminal rendering foundation) — the rendering strategy must be decided and locked before any UI code is written.

---

### Pitfall 2: Keyboard Input Blocking the Game Loop

**What goes wrong:**
`input()` and `sys.stdin.read()` block execution entirely until the user presses Enter. In an idle game the loop must tick every ~100ms to update production counters and refresh the display regardless of user input. Using blocking input freezes the entire game between keypresses, making auto-production appear not to work and the display stale.

**Why it happens:**
`input()` is the instinctive Python approach to "read a key." Developers notice the problem only after wiring up generators and realising production only increments when they press a key.

**How to avoid:**
Use platform-specific non-blocking input from the start:
- **Windows:** `msvcrt.kbhit()` to poll, `msvcrt.getch()` to read — both stdlib.
- **Linux/Mac:** `tty` + `termios` + `select.select()` with a zero timeout — all stdlib.

Wrap this behind a thin `get_key()` abstraction that returns `None` (no key pressed) or the character. The game loop calls `get_key()` on every tick; if it gets `None` it still advances the simulation. Both code paths are stdlib-only and require no third-party packages.

**Warning signs:**
- Any `input()` call inside the main game loop
- Production counter does not increment unless a key is pressed during manual testing

**Phase to address:**
Phase 1 (game loop skeleton) — the input model must be non-blocking from the very first runnable loop.

---

### Pitfall 3: Terminal Flicker from Full-Screen Clears

**What goes wrong:**
`os.system('clear')` / `os.system('cls')` redraws the entire terminal: it sends a clear command to the shell, which blanks the screen for a visible instant before Python prints new content. At a 100ms refresh rate this produces severe, nauseating flicker. It also spawns a subprocess on every tick (slow on Windows).

**Why it happens:**
`os.system('clear')` is the first answer to "how do I clear the screen in Python" in every tutorial. The flicker is only obvious at interactive refresh rates; it does not appear in one-shot scripts.

**How to avoid:**
Use ANSI cursor-positioning to overwrite in place instead of clearing. At the start of each render, move the cursor to home (`\033[H`) without erasing, then write all lines. Only changed regions are redrawn by the terminal. Optionally build the entire frame into a string buffer and write it in one `sys.stdout.write()` call followed by `sys.stdout.flush()` to minimise partial-frame artifacts.

```python
CURSOR_HOME = '\033[H'
CLEAR_LINE  = '\033[K'

def render(state):
    buf = CURSOR_HOME
    for line in build_frame(state):
        buf += line + CLEAR_LINE + '\n'
    sys.stdout.write(buf)
    sys.stdout.flush()
```

**Warning signs:**
- Any `os.system('clear')` or `os.system('cls')` in the render path
- Screen visibly blinks during play

**Phase to address:**
Phase 1 (terminal rendering foundation) — establish the ANSI rendering pattern before building the UI layout.

---

### Pitfall 4: Float Precision Loss at Large Numbers

**What goes wrong:**
Python floats are IEEE 754 doubles with ~15–17 significant decimal digits. Once production accumulates past roughly 10^15–10^16, increments smaller than the current total are silently dropped: `1e16 + 1 == 1e16` evaluates to `True`. The player's points appear to freeze even though generators are running.

**Why it happens:**
Developers use `float` for point totals because it "handles large numbers." Python `int` is arbitrary precision but developers switch to float for division (cost ratios, production rates). The precision cliff only manifests late in the game, making it easy to miss in early testing.

**How to avoid:**
Store all accumulator values (points, lifetime totals) as Python `int` (arbitrary precision, zero overflow). Store rates as `float` for display purposes only. Perform accumulation arithmetic as: `points += int(points_per_tick)`, where `points_per_tick` is computed as a float but truncated/rounded to int before adding. For display, convert to float/scientific notation only at render time.

**Warning signs:**
- Point total stops growing late in a test session
- `points + delta == points` evaluates `True` in a debug print
- Generator production is clearly non-zero but displayed total is static

**Phase to address:**
Phase 2 (generators / auto-production) — implement the accumulation model correctly before any generator math is wired up.

---

### Pitfall 5: Save File Corruption from Non-Atomic Writes

**What goes wrong:**
Writing the save file with `json.dump(state, open('save.json', 'w'))` is not atomic. If the process is killed mid-write (Ctrl+C, power loss, Windows forcibly closing the console), the file is left truncated — valid JSON header, missing closing braces. On next launch `json.load()` throws `JSONDecodeError` and the player loses all progress.

**Why it happens:**
`atexit` handlers are not called when the process is killed by a signal (SIGKILL, Windows task-kill), so the save that "always runs on exit" silently does nothing. Single-file writes are also non-atomic at the OS level.

**How to avoid:**
Write to a temporary file in the same directory, then rename:
```python
import json, os, tempfile

def save(state, path='save.json'):
    dir_ = os.path.dirname(os.path.abspath(path))
    fd, tmp = tempfile.mkstemp(dir=dir_, suffix='.tmp')
    try:
        with os.fdopen(fd, 'w') as f:
            json.dump(state, f)
        os.replace(tmp, path)   # atomic on POSIX; near-atomic on Windows
    except Exception:
        os.unlink(tmp)
        raise
```

`os.replace()` is stdlib and atomic on POSIX; on Windows it is "as atomic as Windows allows" (the old file is never left half-written). Additionally, catch `signal.SIGINT` (Ctrl+C) explicitly to trigger a clean save before exit.

**Warning signs:**
- Save uses `open(path, 'w')` directly without a temp-and-rename pattern
- No `signal.SIGINT` handler registered
- Manual test: start the game, Ctrl+C mid-run, reopen — does it load cleanly?

**Phase to address:**
Phase 3 (save/load system) — atomic write pattern must be in the first save implementation, not retrofitted later.

---

### Pitfall 6: Game Loop Drift (time.sleep Inaccuracy on Windows)

**What goes wrong:**
Windows has a default timer resolution of ~15.6 ms. `time.sleep(0.1)` may actually sleep for 110–130 ms. Over time the loop runs fewer ticks than intended, causing production to be silently under-counted. A generator rated at "10 pts/sec" may only produce 7–8 pts/sec in practice.

**Why it happens:**
Developers assume `time.sleep(0.1)` fires exactly every 100ms. The deviation only becomes obvious when comparing expected vs. actual production over several minutes.

**How to avoid:**
Use wall-clock delta timing instead of relying on sleep precision. Record `time.monotonic()` at the start of each tick; calculate `delta = now - last_tick`; apply production as `points += rate * delta`. The game simulation advances by actual elapsed time, not by "hoped-for" tick duration. Sleep is still used to yield CPU but the simulation is immune to its inaccuracy.

```python
import time

last = time.monotonic()
while running:
    now = time.monotonic()
    delta = now - last
    last = now
    update_simulation(delta)
    render()
    time.sleep(0.05)   # rough pacing only; simulation uses delta
```

**Warning signs:**
- Production accumulation uses a fixed `+= rate / ticks_per_second` without measuring actual elapsed time
- Tested production rate on Linux matches, but Windows rate is consistently lower

**Phase to address:**
Phase 1 (game loop skeleton) — the delta-time pattern must be the foundation before any production math is added.

---

### Pitfall 7: Prestige Resets Partial State (Silent Bug)

**What goes wrong:**
Prestige is supposed to reset points, generators, and upgrades while preserving the prestige multiplier and lifetime stats. If the reset forgets to zero a field — commonly: upgrade unlock flags, generator count dict, or multiplier stack — the player starts the next run with hidden advantages (ghost upgrades) or the prestige multiplier is applied twice on the second prestige.

**Why it happens:**
Game state accumulates fields incrementally during development. The prestige reset function is written early and never updated when new state fields are added. There is no canonical list of "what resets vs. what persists."

**How to avoid:**
Model state as two explicit, separate data structures from the start:
- `RunState`: everything that resets on prestige (points, generators, upgrades purchased, multipliers from this run)
- `PersistentState`: everything that survives prestige (prestige count, cumulative prestige bonus, lifetime points earned)

Prestige simply replaces `RunState` with a fresh default instance. There is no field-by-field wipe; the structure enforces completeness.

**Warning signs:**
- A single flat dict/object holds all game state
- Prestige function manually sets fields to zero one by one
- No test that performs two consecutive prestiges and verifies starting conditions are identical

**Phase to address:**
Phase 4 (prestige system) — the `RunState`/`PersistentState` split should be established at Phase 2 (generators) when state complexity starts growing, before prestige is implemented.

---

## Technical Debt Patterns

| Shortcut | Immediate Benefit | Long-term Cost | When Acceptable |
|----------|-------------------|----------------|-----------------|
| `os.system('clear')` for screen refresh | Zero-effort clear | Visible flicker at >5 FPS refresh; subprocess overhead | Never — ANSI cursor-home is 3 lines of code |
| `float` for all numeric state | Easier division for rates | Precision loss above 10^15; production freeze bug | Never for accumulators; OK for rate display only |
| Single flat dict for all game state | Simple to start | Prestige reset bugs; no clear boundary between run/persistent data | Only acceptable if prestige is explicitly out of scope |
| `input()` for keyboard | Familiar API | Blocks game loop; idle production freezes | Never in main loop; OK only for startup prompts |
| Direct `json.dump()` to final file | One line of code | Save corruption on kill/Ctrl+C | Never — atomic write is ~10 lines of stdlib |
| Hardcoded upgrade costs | Fast to prototype | Balance is impossible to adjust without touching many places | MVP only, must be extracted to a config structure before Phase 2 is done |

---

## Integration Gotchas

| Integration | Common Mistake | Correct Approach |
|-------------|----------------|------------------|
| Windows ANSI/VT100 | Assuming ANSI codes work in all terminals | Call `os.system('')` or enable `ENABLE_VIRTUAL_TERMINAL_PROCESSING` via ctypes at startup; fall back gracefully if not supported |
| `atexit` for save-on-exit | Assuming atexit fires on Ctrl+C or kill | Register a `signal.SIGINT` handler explicitly; atexit only fires on clean Python exit |
| `msvcrt` on Linux | Using `msvcrt` without platform guard | Wrap in `if sys.platform == 'win32'` / `else` branches; both are stdlib |
| `time.monotonic` vs `time.time` | Using `time.time()` for delta timing | `time.monotonic()` never goes backward (NTP adjustments, DST); always prefer for game loops |

---

## Performance Traps

| Trap | Symptoms | Prevention | When It Breaks |
|------|----------|------------|----------------|
| Rebuilding entire UI string every tick unconditionally | CPU spikes to 100% at high upgrade counts | Only rebuild changed sections; or cap refresh rate to 10 FPS (100ms) instead of ticking every 16ms | Once upgrade list exceeds ~20 items and render happens at >20 FPS |
| `str()` on very large Python ints on every frame | Render slows noticeably at late-game numbers | Cache the formatted display string; only reformat when the value changes | Above 10^50 — Python int-to-string for huge numbers is O(n^2) |
| Saving on every tick | Disk I/O visible in profiler; SSD wear | Save on exit + optional periodic save every 30s, not every game tick | Immediately on slow HDDs or network drives |

---

## UX Pitfalls

| Pitfall | User Impact | Better Approach |
|---------|-------------|-----------------|
| No "pts/sec" display | Player cannot tell if generators are working; no sense of progress | Always show current production rate next to point total |
| Upgrade cost shown as raw float (e.g., `1234567.891`) | Unreadable at large numbers | Format with suffix notation: `1.23M`, `456K`, `2.1B` from the start |
| Prestige threshold not visible | Player does not know when prestige becomes available | Show a persistent "Prestige available at X pts" line that updates live |
| No confirmation before prestige | Player accidentally resets a long run | Require a second keypress to confirm prestige ("Press P again to confirm") |
| Game exits without save confirmation | Player closes terminal; progress lost | Print save confirmation message on exit ("Progress saved.") |
| Upgrade already purchased but still listed | Confusing UI clutter | Mark purchased one-time upgrades as `[OWNED]` or hide them |

---

## "Looks Done But Isn't" Checklist

- [ ] **Keyboard input:** Works on both Windows (`msvcrt`) and Linux (`termios`/`select`) — test on both, not just dev platform
- [ ] **Save/load round-trip:** Save, kill process (not clean exit), reload — all state intact and JSON valid
- [ ] **Prestige state isolation:** Perform two consecutive prestiges — second run starts with identical conditions to first (no ghost state)
- [ ] **Float precision:** Run simulation to 10^16+ points — production counter still increments visibly
- [ ] **Windows ANSI:** Run in Windows CMD (not Windows Terminal) — no raw escape code garbage printed
- [ ] **Offline progress:** Close game, wait 30s, reopen — production for the elapsed time is credited on load
- [ ] **Upgrade balance:** Can reach first prestige threshold in ~5–10 minutes of active play (not 2 minutes or 2 hours)

---

## Recovery Strategies

| Pitfall | Recovery Cost | Recovery Steps |
|---------|---------------|----------------|
| Curses on Windows | HIGH | Rewrite entire UI layer using ANSI codes; all curses calls must be replaced |
| Float precision loss | MEDIUM | Audit all state fields; change accumulators to `int`; test save migration |
| Save corruption | LOW if caught early | Add atomic write + backup file (`save.json.bak`); add JSON repair on load failure |
| Blocking input | MEDIUM | Restructure main loop; separate tick loop from input poll; may require refactor of event handling |
| Prestige state leakage | MEDIUM | Introduce `RunState`/`PersistentState` split; audit all state fields; add prestige regression test |
| Screen flicker | LOW | Replace `os.system('clear')` with ANSI cursor-home; 1-hour fix |
| Loop drift on Windows | LOW | Add delta-time to update call; ~30 minute change if loop is well-structured |

---

## Pitfall-to-Phase Mapping

| Pitfall | Prevention Phase | Verification |
|---------|------------------|--------------|
| Windows curses incompatibility | Phase 1 — Game loop + rendering foundation | Run `python game.py` on Windows CMD with no `import curses` present |
| Blocking keyboard input | Phase 1 — Game loop + rendering foundation | Production counter increments with no keypresses for 10 seconds |
| Terminal flicker | Phase 1 — Game loop + rendering foundation | Run at 10 FPS; no visible blink in Windows CMD and Linux terminal |
| Game loop drift | Phase 1 — Game loop + rendering foundation | Production rate measured over 60s matches configured rate within 5% on Windows |
| Float precision loss | Phase 2 — Generators and auto-production | Simulate 10^17 points in unit test; counter still increments |
| Save file corruption | Phase 3 — Save/load system | Kill process mid-write 10 times; every reload succeeds |
| Prestige state leakage | Phase 4 — Prestige system | Two consecutive prestiges produce identical starting state |
| Upgrade balance | Phase 2 + Phase 4 — Generators and prestige | Playtest: reach first prestige in 5–10 minutes |

---

## Sources

- Python `curses` Windows limitations: [Python docs — curses](https://docs.python.org/3/library/curses.html) | [windows-curses PyPI](https://pypi.org/project/windows-curses/) | [DevDungeon curses on Windows](https://www.devdungeon.com/content/curses-windows-python) — MEDIUM confidence (official docs + third-party verification)
- Non-blocking keyboard input: [Non-blocking console input](https://darkcoding.net/software/non-blocking-console-io-is-not-possible/) | [Python async keyboard gist](https://gist.github.com/Artiomio/a12fe54afe34873cbf0d46748172aa8e) — MEDIUM confidence (multiple community sources)
- Windows ANSI/VT100: [Python bug tracker #40134](https://bugs.python.org/issue40134) | [ANSI escape codes Windows CMD](https://ss64.com/nt/syntax-ansi.html) — MEDIUM confidence (official Python tracker + Microsoft docs)
- Terminal flicker / ANSI rendering: [glances flicker issue](https://github.com/nicolargo/glances/issues/2490) | [ANSI escape code reference](https://www.lihaoyi.com/post/BuildyourownCommandLinewithANSIescodees.html) — MEDIUM confidence
- Float precision in idle games: [Python float overflow GeeksforGeeks](https://www.geeksforgeeks.org/python/overflowerror-convert-int-large-to-float-in-python/) | [InnoGames dealing with huge numbers](https://blog.innogames.com/dealing-with-huge-numbers-in-idle-games/) — MEDIUM confidence
- Atomic JSON save: [Safe atomic JSON writes gist](https://gist.github.com/therightstuff/cbdcbef4010c20acc70d2175a91a321f) | [Atomic file operations](https://iifx.dev/en/articles/460341744/how-to-implement-atomic-file-operations-in-python-for-crash-safe-data-storage) — MEDIUM confidence
- `atexit` signal limitation: [CPython issue #98318](https://github.com/python/cpython/issues/98318) | [atexit docs](https://www.geeksforgeeks.org/python/python-exit-handlers-atexit/) — HIGH confidence (official CPython issue tracker)
- Windows timer resolution: [time.sleep accuracy](https://www.pythontutorials.net/blog/how-accurate-is-python-s-time-sleep/) | [The 1ms lie](https://buildsoftwaresystems.com/post/why-sleep-fails-windows-linux/) — MEDIUM confidence
- Idle game math and balance: [The Math of Idle Games Part I](https://blog.kongregate.com/the-math-of-idle-games-part-i/) | [Balancing Idle Idol](https://www.gamedeveloper.com/design/balancing-tips-how-we-managed-math-on-idle-idol/) | [Numbers Getting Bigger (Envato Tuts+)](https://code.tutsplus.com/numbers-getting-bigger-the-design-and-math-of-incremental-games--cms-24023a) — MEDIUM confidence (industry sources, not Python-specific)

---
*Pitfalls research for: Python terminal idle clicker game (stdlib only, Windows + Linux/Mac)*
*Researched: 2026-02-20*
