---
phase: 01-core-loop
verified: 2026-02-20T16:00:00Z
status: human_needed
score: 11/11 must-haves verified
human_verification:
  - test: "Run `python game.py` and press SPACE repeatedly until the count exceeds 1000"
    expected: "Counter displays '1.0K' (not '1000'). Points increment visible immediately on each SPACE press."
    why_human: "Real-time terminal interaction — cannot verify key-press-to-render latency or visual immediacy programmatically"
  - test: "While game is running, resize the terminal window smaller then larger"
    expected: "No ghost text artifacts left behind. Display re-centers correctly after resize."
    why_human: "ERASE_DOWN and resize behavior requires live terminal observation"
  - test: "Press Q while the game is running"
    expected: "Game exits, terminal is fully restored — command prompt reappears, typing echoes normally, shell history is visible"
    why_human: "Terminal restore correctness requires human observation of shell state after exit"
  - test: "Press Ctrl+C while the game is running"
    expected: "Game exits cleanly, terminal is NOT left in raw mode — shell echoes input normally"
    why_human: "SIGINT cleanup correctness requires live terminal observation, not programmable from the same process"
  - test: "Observe the display for several seconds without pressing any keys"
    expected: "Screen refreshes continuously at 20 Hz with no visible flicker — cursor-home overwrite, not clear-screen"
    why_human: "Flicker perception is a visual phenomenon that cannot be measured programmatically"
---

# Phase 01: Core Loop Verification Report

**Phase Goal:** Players can open the game, click to earn points, and see their progress displayed cleanly in a flicker-free terminal
**Verified:** 2026-02-20T16:00:00Z
**Status:** human_needed
**Re-verification:** No — initial verification

## Goal Achievement

### Observable Truths

| #  | Truth | Status | Evidence |
|----|-------|--------|---------|
| 1  | `format_number(999)` returns `'999'` (raw int below 1000) | VERIFIED | `python -c` confirmed: `'999'` |
| 2  | `format_number(1000)` returns `'1.0K'` (threshold at exactly 1000) | VERIFIED | `python -c` confirmed: `'1.0K'` |
| 3  | `format_number(1500)` returns `'1.5K'` | VERIFIED | Test suite passes; `test_k_range` covers this |
| 4  | `format_number(1_500_000)` returns `'1.5M'` | VERIFIED | `python -c` confirmed: `'1.5M'` |
| 5  | `format_number(2_300_000_000)` returns `'2.3B'` | VERIFIED | `python -c` confirmed: `'2.3B'` |
| 6  | `format_number(4_100_000_000_000)` returns `'4.1T'` | VERIFIED | `python -c` confirmed: `'4.1T'` |
| 7  | GameState holds `points` (int) and `pts_per_sec` (float), both initialized to zero | VERIFIED | `GameState()` asserted: `points=0, pts_per_sec=0.0, running=True` |
| 8  | KBHit cross-platform keyboard reader exists with `kbhit()` and `getch()` | VERIFIED | Both methods present; `os.name` branching confirmed; Windows `msvcrt` path and POSIX `select()` path both implemented |
| 9  | POSIX terminal settings restored on exit via atexit | VERIFIED | `atexit.register(self._restore)` in `KBHit.__init__`; `tty.setcbreak()` confirmed (not `setraw`) |
| 10 | Renderer produces centered `Points: X`, `Points/sec: Y`, blank line, footer | VERIFIED | `_build_frame()` executed live: `'Points: 1.5K'`, `'Points/sec: 0.0'`, `'[SPACE] Click  [Q] Quit'` all present; 10 top-padding lines confirmed for 80x24 |
| 11 | game.py wires all modules with 20 Hz tick loop, input handling, and triple cleanup | VERIFIED | All imports confirmed (`from state import GameState`, `from input import KBHit`, `import renderer`); `atexit.register`, `signal.signal(SIGINT)`, `try/finally` all present; `TICK_INTERVAL = 0.05`; no `print()` calls |

**Score:** 11/11 truths verified (automated)

### Required Artifacts

| Artifact | Expected | Status | Details |
|----------|----------|--------|---------|
| `utils.py` | `format_number()` — pure int to str | VERIFIED | 13 lines; `def format_number`; no imports; all K/M/B/T thresholds present; commit `d55e70a` |
| `tests/test_utils.py` | 7-method unittest suite | VERIFIED | Exactly 7 test methods: `test_zero`, `test_below_1000`, `test_exactly_1000`, `test_k_range`, `test_m_range`, `test_b_range`, `test_t_range`; all pass (`Ran 7 tests in 0.001s — OK`); commit `ba0bdff` |
| `state.py` | `GameState` dataclass | VERIFIED | 8 lines; `@dataclass` with `points: int = 0`, `pts_per_sec: float = 0.0`, `running: bool = True`; stdlib only; commit `1872456` |
| `input.py` | `KBHit` — cross-platform non-blocking keyboard | VERIFIED | 50 lines; `os.name` branching; `msvcrt` (Windows) + `termios/tty/select` (POSIX); `atexit.register`; `UnicodeDecodeError` handling; commit `57578ec` |
| `renderer.py` | `setup()`, `render()`, `cleanup()`, Windows ANSI | VERIFIED | 70 lines; all 6 ANSI constants; `ctypes.WinDLL('kernel32')` with `0x0004` flag; `ERASE_DOWN` after every frame; `shutil.get_terminal_size()` per-tick; `sys.stdout.write()` throughout; commit `abcd066` |
| `game.py` | Entry point — `main()`, game loop, input handling | VERIFIED | 73 lines; `TICK_INTERVAL = 0.05`; input drained before tick gate; triple cleanup (`atexit` + `SIGINT` + `try/finally`); no `print()` calls; commit `fbcb3e8` |

### Key Link Verification

| From | To | Via | Status | Details |
|------|----|-----|--------|---------|
| `tests/test_utils.py` | `utils.py` | `from utils import format_number` | WIRED | `sys.path.insert` ensures root import; pattern present at line 5 |
| `renderer.py` | `utils.py` | `from utils import format_number` | WIRED | Line 6 of `renderer.py`; `format_number()` called in `_build_frame()` |
| `renderer.py` | `state.py` | `from state import GameState` | WIRED | Line 7 of `renderer.py`; `GameState` used as type hint in `render()` and `_build_frame()` |
| `renderer.py` | `sys.stdout` | `sys.stdout.write()` + `sys.stdout.flush()` | WIRED | All 3 public functions (`setup`, `render`, `cleanup`) use `sys.stdout.write()` + `flush()` |
| `game.py` | `renderer.py` | `import renderer` | WIRED | `renderer.setup()`, `renderer.render(state)`, `renderer.cleanup()` all called |
| `game.py` | `input.py` | `from input import KBHit` | WIRED | `KBHit()` instantiated; `kb.kbhit()` and `kb.getch()` called in `_handle_input()` |
| `game.py` | `state.py` | `from state import GameState` | WIRED | `GameState()` instantiated; `state.points += 1` and `state.running = False` used |
| `game.py` | `time` | `time.perf_counter()` fixed-tick loop | WIRED | `last_tick = time.perf_counter()` + `now = time.perf_counter()` in `_game_loop()` |
| `input.py` | `termios/msvcrt` | `os.name` branch | WIRED | Module-level `if os.name == 'nt': import msvcrt` with `else: import termios, tty, select` |

### Requirements Coverage

| Requirement | Source Plan(s) | Description | Status | Evidence |
|-------------|---------------|-------------|--------|---------|
| CORE-01 | 01-02, 01-04 | User can press a key to earn points (click mechanic) | VERIFIED | `KBHit.kbhit()` + `kbhit.getch()` in `input.py`; `state.points += 1` on SPACE in `game.py`; `state.running = False` on Q |
| CORE-02 | 01-03, 01-04 | User sees current points total displayed in real time | VERIFIED | `renderer.render(state)` called every tick; `f'Points: {pts_str}'` in `_build_frame()`; `sys.stdout.flush()` ensures immediate display |
| CORE-03 | 01-02, 01-04 | User sees current points/sec production rate in real time | VERIFIED | `f'Points/sec: {pps_str}'` where `pps_str = f'{state.pts_per_sec:.1f}'`; shows `0.0` in Phase 1 as specified |
| CORE-04 | 01-01 | Large numbers formatted with K/M/B/T suffixes | VERIFIED | `format_number()` in `utils.py`; all 7 tests pass; used in `renderer._build_frame()` via `format_number(state.points)` |
| CORE-05 | 01-03, 01-04 | Terminal display refreshes without user input, no flicker | VERIFIED (automated) | 20 Hz tick loop renders independently of input; `CURSOR_HOME + frame + ERASE_DOWN` (overwrite, not clear-screen); HUMAN CHECK required for visual flicker |

No orphaned requirements: all five CORE-01 through CORE-05 are claimed by at least one plan and have implementation evidence.

### Anti-Patterns Found

| File | Line | Pattern | Severity | Impact |
|------|------|---------|----------|--------|
| — | — | — | — | None found |

No TODO/FIXME/PLACEHOLDER comments. No empty handlers. No stub return values. No `print()` calls in game code. No external dependencies.

### Human Verification Required

The 5 items below cannot be verified programmatically because they depend on live terminal interaction, real-time rendering perception, and post-exit shell state.

---

#### 1. SPACE Click — Immediate Counter Update + K/M/B/T Threshold

**Test:** Run `python game.py`. Press SPACE repeatedly until the counter exceeds 1000.
**Expected:** Each SPACE press increments "Points:" immediately. At 1000 points the display switches from `1000` to `1.0K`. Continue to confirm `1.5K`, etc.
**Why human:** Key-press-to-render latency and the visual immediacy of the counter update cannot be measured from a non-interactive test runner.

---

#### 2. Terminal Resize — No Ghost Text

**Test:** While the game is running, drag the terminal window smaller then larger.
**Expected:** No leftover text artifacts from previous renders. Display re-centers correctly at new dimensions.
**Why human:** ERASE_DOWN and resize adaptation requires live terminal observation.

---

#### 3. Q Exit — Terminal Fully Restored

**Test:** Run `python game.py`, press Q.
**Expected:** Game exits to the command prompt. The terminal is fully restored: typing echoes normally, shell history is visible, cursor is visible.
**Why human:** Terminal restore correctness (cursor visible, echo active, no raw-mode residue) requires observing the shell state after the process exits.

---

#### 4. Ctrl+C Exit — Terminal NOT Broken

**Test:** Run `python game.py`, press Ctrl+C.
**Expected:** Game exits cleanly. Shell echoes input. No `reset` command required.
**Why human:** SIGINT handler path terminates the process; the resulting shell state must be observed by a human.

---

#### 5. No Visible Flicker During Auto-Refresh

**Test:** Run `python game.py` and observe the display for several seconds without pressing any keys.
**Expected:** Screen refreshes smoothly at 20 Hz. No blank-screen flash between frames (cursor-home overwrite, not clear-screen).
**Why human:** Flicker is a perceptual phenomenon. The code uses the correct technique (`CURSOR_HOME` overwrite), but the actual visual result depends on the terminal emulator and must be confirmed by observation.

---

### Gaps Summary

No gaps found. All 11 automated must-haves are verified at all three levels (exists, substantive, wired). All 5 requirement IDs (CORE-01 through CORE-05) have implementation evidence. No anti-patterns or stub code detected. Tests execute and pass (7/7). Syntax checks pass across all 5 source files.

The only outstanding items are the 5 human verification checks above, which cover interactive and perceptual behaviors that are correct by code inspection but cannot be asserted without running the game.

---

_Verified: 2026-02-20T16:00:00Z_
_Verifier: Claude (gsd-verifier)_
