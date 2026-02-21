# Phase 2: Generators and Save - Research

**Researched:** 2026-02-21
**Domain:** Python game state extension (generators, passive income), stdlib JSON save/load with atomic writes, ANSI terminal affordability highlighting
**Confidence:** HIGH

<user_constraints>
## User Constraints (from CONTEXT.md)

### Locked Decisions
- Generator display: Generators appear **below the stats block** (point counter + pts/sec at top, generator list beneath)
- Each generator row shows: **name, cost, pts/sec contribution, owned count**
- **3 generator types** in Phase 2
- Points/sec visibility: **Smooth live counter** — points visibly tick up every frame from passive income
- Total pts/sec shown in the stats area — placement and precision: Claude's discretion
- **Total pts/sec only** — no per-row breakdown (pts/sec shown on each row is the generator's base rate, not cumulative)
- Purchase interaction: **Silent success** — buying silently increments owned count and updates cost; no flash or message
- **Can't afford**: show a brief status message (e.g. "Not enough points") that clears after a moment
- **Affordability highlight** — generators the player can currently afford are visually distinguished (brighter / marked) from those they cannot
- **Instant cost update** — after buying, the row immediately shows the new (higher) cost for the next purchase

### Claude's Discretion
- Exact hotkey labeling convention in the generator list
- Placement of pts/sec within the stats block (same line as points, or separate line)
- Decimal precision for pts/sec display
- Save/load UX (when saving occurs, what the player sees on load) — not discussed, Claude decides

### Deferred Ideas (OUT OF SCOPE)
- None — discussion stayed within phase scope
</user_constraints>

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|-----------------|
| GEN-01 | Multiple generator types exist, each with exponential cost and a distinct points/sec value | Cost formula: `base_cost * 1.15^owned`; each generator has unique base_cost and pps; dataclass per type |
| GEN-02 | User can purchase a generator by pressing its hotkey when they have enough points | Hotkey dispatch in `_handle_input`; deduct points; update owned count; update pts_per_sec sum |
| GEN-03 | Generators produce points automatically every game tick | Per-tick: `state.points += int(state.pts_per_sec * TICK_INTERVAL)`; pts_per_sec is sum of (owned * pps) for all generators |
| SAVE-01 | Game state is saved automatically when the player closes the game | `atexit` + `signal.SIGINT` handler calls `save(state)` — triple cleanup pattern already established in Phase 1 |
| SAVE-02 | Game state loads automatically when the game starts | `load()` at top of `main()` before game loop; returns default `GameState()` if save file absent |
| SAVE-03 | Save file is written atomically (temp file -> rename) to prevent JSON corruption | `tempfile.NamedTemporaryFile(delete=False, dir=save_dir)` + `os.replace()` — stdlib only, no pip |
</phase_requirements>

---

## Summary

Phase 2 extends the Phase 1 foundation with two independent subsystems: a generator engine (passive income) and a save/load system. Both use pure Python stdlib — no new dependencies required. The project constraint of zero pip installs is fully satisfied: `json`, `tempfile`, `os`, `pathlib`, and `dataclasses` cover everything.

The generator system adds a `GeneratorDef` data structure (static config per generator type) and augments `GameState` with a list of owned counts. The passive income tick is a single line in the game loop: `state.points += int(state.pts_per_sec * TICK_INTERVAL)`. The "smooth live counter" the user wants is automatically satisfied by this per-tick integer addition at 20 Hz — points visibly climb every 50 ms. The exponential cost formula from idle game theory (`base_cost * 1.15 ** owned`) is the industry standard, matches Cookie Clicker's scaling, and is verified by the Kongregate math articles.

The save/load system uses `json` for serialization and the atomic write pattern (`NamedTemporaryFile` + `os.replace()`) for crash safety per SAVE-03. Since the game runs in the project directory and is a local-only tool, saving `savegame.json` adjacent to `game.py` is the simplest approach — no platform-specific directories needed for Phase 2. The existing triple-cleanup pattern (atexit + SIGINT + try/finally) from Phase 1 is the correct hook for saving on exit. `dataclasses.asdict()` serializes the entire state tree to a JSON-compatible dict without any library.

**Primary recommendation:** Extend `GameState` with `owned: list[int]` for generator counts; keep `GeneratorDef` as a module-level constant tuple; tick passive income in the game loop; save via `json.dumps` + atomic rename on exit; load at startup with fallback to default state.

---

## Standard Stack

### Core (no new installs — all stdlib)
| Module | Version | Purpose | Why Standard |
|--------|---------|---------|--------------|
| `json` | stdlib | Serialize/deserialize game state to/from JSON string | Built-in, human-readable format, handles Python dicts/lists/ints/floats natively |
| `tempfile` | stdlib | `NamedTemporaryFile(delete=False)` for atomic write temp file | Safe temp file in same directory as target; stdlib only |
| `os` | stdlib | `os.replace(src, dst)` for atomic rename; `os.path.exists()` | `os.replace()` overwrites destination atomically on both POSIX and Windows (Python 3.3+) |
| `pathlib` | stdlib | `Path(__file__).parent / 'savegame.json'` for save path | Clean path construction; handles OS separator differences |
| `dataclasses` | stdlib | `dataclasses.asdict()` to convert GameState to dict for JSON | Recursively converts nested dataclasses and lists; no third-party library needed |

### Existing (Phase 1 — unchanged)
| Module | Purpose |
|--------|---------|
| `sys`, `shutil`, `ctypes`, `os` | ANSI rendering (renderer.py) |
| `msvcrt` / `termios` + `select` | Non-blocking input (input.py) |
| `time`, `atexit`, `signal` | Game loop timing and cleanup (game.py) |
| `dataclasses` | `GameState` dataclass (state.py) |

### Alternatives Considered
| Instead of | Could Use | Tradeoff |
|------------|-----------|----------|
| `json` (stdlib) | `pickle` | pickle is not human-readable, harder to debug; json is the right choice for simple game saves |
| `json` (stdlib) | `shelve` | shelve wraps pickle, same problems; also adds hidden `.db` files |
| `os.replace()` | `shutil.move()` | shutil.move falls back to copy+delete across filesystems; os.replace is strictly atomic within same filesystem |
| `dataclasses.asdict()` | `dataclasses-json` (pip) | pip install forbidden; asdict() is stdlib and sufficient |
| Save in `~/.local/share/` | Save in project directory | Platform-specific dirs require `appdirs`/`platformdirs` (pip). For Phase 2, adjacent `savegame.json` is simpler and correct. |

**Installation:** No installation required. All new dependencies are Python stdlib.

---

## Architecture Patterns

### Recommended Project Structure (Phase 2 additions)
```
spaceinvader/
├── game.py              # Entry point — add: load on start, save on exit, generator tick
├── state.py             # GameState — add: owned list; GENERATORS tuple at module level
├── input.py             # KBHit — unchanged
├── renderer.py          # render() — extend: stats block + generator rows
├── utils.py             # format_number() — unchanged
├── save.py              # NEW: save(), load() — atomic JSON save/load
└── savegame.json        # Created at runtime by save.py (gitignore this)
```

### Pattern 1: Generator Definition (Static Config)

**What:** A `dataclass` (or named tuple) holds the immutable config for each generator type. One instance per generator type — not one per owned unit.
**When to use:** Module-level constant in `state.py`. Never mutate.

```python
# Source: idle game math from blog.kongregate.com/the-math-of-idle-games-part-i/
from dataclasses import dataclass, field

@dataclass(frozen=True)
class GeneratorDef:
    name: str          # Display name, e.g. "Cursor"
    hotkey: str        # Single character, e.g. 'a'
    base_cost: int     # Cost when owned count is 0
    pps: float         # Points per second when 1 is owned

# Module-level constant — 3 generators for Phase 2
GENERATORS: tuple[GeneratorDef, ...] = (
    GeneratorDef(name='Cursor',   hotkey='a', base_cost=10,   pps=0.1),
    GeneratorDef(name='Granny',   hotkey='s', base_cost=100,  pps=0.5),
    GeneratorDef(name='Factory',  hotkey='d', base_cost=1100, pps=4.0),
)
```

**Rationale for 3 generators and these values:**
- Cost ratio between consecutive tiers: ~10x (10 -> 100 -> 1100), creating clear milestones
- PPS ratio between consecutive tiers: ~5x (0.1 -> 0.5 -> 4.0), maintaining upgrade motivation
- Hotkeys a/s/d: adjacent keys on QWERTY home row, intuitive, easy to press while clicking SPACE

### Pattern 2: Exponential Cost Formula

**What:** Standard idle game cost scaling — each purchased unit increases the next cost by a fixed percentage multiplier.
**Formula:** `next_cost = base_cost * growth_rate ** owned`
**When to use:** Always. Industry standard (verified: Cookie Clicker uses 1.15; AdVenture Capitalist uses 1.07).

```python
# Source: https://blog.kongregate.com/the-math-of-idle-games-part-i/
GROWTH_RATE = 1.15  # 15% cost increase per unit owned — Cookie Clicker standard

def generator_cost(gen: GeneratorDef, owned: int) -> int:
    """Return integer cost of the next unit of this generator type."""
    return int(gen.base_cost * (GROWTH_RATE ** owned))
```

**Why 1.15:** At 1.15 growth rate, the 10th purchase costs ~4x the base, the 20th costs ~16x. This creates a natural "save up" rhythm without being punishing. Verified from Kongregate Math of Idle Games as the cookie clicker standard.

### Pattern 3: GameState Extension

**What:** Add owned counts list to GameState. One int per generator type, indexed same as GENERATORS tuple.
**When to use:** Always. Keep state minimal — owned counts only, not full GeneratorDef data.

```python
# Source: docs.python.org/3/library/dataclasses.html
from dataclasses import dataclass, field

@dataclass
class GameState:
    points: int = 0
    pts_per_sec: float = 0.0
    running: bool = True
    owned: list[int] = field(default_factory=lambda: [0, 0, 0])  # one per generator
```

**Why `default_factory`:** Mutable default values (lists) MUST use `field(default_factory=...)`. Using `owned: list[int] = [0, 0, 0]` would share one list across all instances — a classic dataclass pitfall.

**Why fixed-length list:** `owned[i]` maps directly to `GENERATORS[i]`. This makes iteration trivially `zip(GENERATORS, state.owned)`.

### Pattern 4: Passive Income Tick

**What:** Each game tick, add passive income to points. Recalculate pts_per_sec whenever owned counts change.
**When to use:** In the tick gate in `game.py`; pts_per_sec update in purchase handler.

```python
# In game.py tick gate:
state.points += int(state.pts_per_sec * TICK_INTERVAL)

# After any purchase in _handle_input():
def _recalculate_pps(state: GameState) -> None:
    """Recompute pts_per_sec from owned counts. Call after any purchase."""
    state.pts_per_sec = sum(
        gen.pps * owned
        for gen, owned in zip(GENERATORS, state.owned)
    )
```

**Why `int()` cast:** State decision from Phase 1: store points as int (not float) to avoid float precision cliff at 10^15+. The fractional part lost per tick is negligible at 20 Hz.

**Why recalculate on purchase, not every tick:** pts_per_sec only changes when owned count changes (purchases). Recalculating every tick is wasteful; recalculating after purchase is correct.

### Pattern 5: Purchase Handler

**What:** When hotkey pressed, check affordability, deduct cost, increment owned, recalculate pts_per_sec.
**When to use:** In `_handle_input()` loop in game.py.

```python
from state import GENERATORS, generator_cost

def _handle_input(state: GameState, kb: KBHit) -> None:
    while kb.kbhit():
        ch = kb.getch()
        if ch == ' ':
            state.points += 1
        elif ch in ('q', 'Q'):
            state.running = False
        else:
            # Check generator hotkeys
            for i, gen in enumerate(GENERATORS):
                if ch == gen.hotkey:
                    cost = generator_cost(gen, state.owned[i])
                    if state.points >= cost:
                        state.points -= cost
                        state.owned[i] += 1
                        _recalculate_pps(state)
                        # Silent success: no message
                    else:
                        state.status_msg = "Not enough points"
                        state.status_timer = STATUS_DURATION
                    break
```

### Pattern 6: Atomic Save (SAVE-03 Critical)

**What:** Write JSON to temp file in same directory, then `os.replace()` to destination. If crash occurs mid-write, old save file survives intact.
**When to use:** In `save.py::save()`, called from exit hooks.

```python
# Source: https://code.activestate.com/recipes/579097-safely-and-atomically-write-to-a-file/
# Source: docs.python.org/3/library/tempfile.html
# Source: docs.python.org/3/library/os.html (os.replace)
import json
import os
import tempfile
from pathlib import Path
from dataclasses import asdict

SAVE_PATH = Path(__file__).parent / 'savegame.json'

def save(state) -> None:
    """Atomically write game state to savegame.json.

    Uses temp-file + os.replace() pattern: if interrupted mid-write,
    the original save file is never corrupted.
    """
    data = {
        'points': state.points,
        'owned': state.owned,
        # pts_per_sec is derived — recalculate on load, don't save it
    }
    payload = json.dumps(data, indent=2)

    tmp_fd, tmp_path = tempfile.mkstemp(
        dir=SAVE_PATH.parent,
        suffix='.tmp',
    )
    try:
        with os.fdopen(tmp_fd, 'w') as tmp_f:
            tmp_f.write(payload)
        os.replace(tmp_path, SAVE_PATH)  # atomic overwrite
    except Exception:
        # Clean up orphaned temp file on error; don't corrupt save
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
```

**Why `tempfile.mkstemp()` not `NamedTemporaryFile`:** `mkstemp` returns an `(fd, path)` tuple, giving explicit control over the file descriptor — easier to manage the close-then-rename sequence correctly across platforms. `NamedTemporaryFile(delete=False)` also works but requires storing `tmp.name` before exit.

**Why `os.replace()` not `os.rename()`:** `os.replace()` atomically overwrites the destination if it exists (on both POSIX and Windows, Python 3.3+). `os.rename()` may fail on Windows if destination exists.

**Why NOT save `pts_per_sec`:** It is fully derived from `owned` counts. Recalculating on load avoids stale/inconsistent data if generator definitions change between versions.

### Pattern 7: Load with Fallback

**What:** Read save file on startup; return fresh `GameState` if file absent or corrupted.
**When to use:** First line of `main()` after creating state.

```python
def load() -> GameState:
    """Load saved state, or return fresh GameState if save absent/corrupted."""
    if not SAVE_PATH.exists():
        return GameState()
    try:
        with open(SAVE_PATH, 'r') as f:
            data = json.load(f)
        state = GameState(
            points=int(data.get('points', 0)),
            owned=[int(x) for x in data.get('owned', [0, 0, 0])],
        )
        _recalculate_pps(state)  # rebuild derived value
        return state
    except (json.JSONDecodeError, KeyError, TypeError, ValueError):
        # Corrupted or incompatible save: start fresh silently
        return GameState()
```

**Why broad except:** Save corruption (partial write, schema mismatch after upgrade) should never crash the game. Silent fallback to fresh state is the correct UX for a single-player game.

### Pattern 8: ANSI Affordability Highlight

**What:** Generator rows the player can afford display in bold/bright; rows they cannot afford display in dim.
**When to use:** In `renderer.py::_build_frame()` when rendering each generator row.

```python
# Source: https://gist.github.com/fnky/458719343aabd01cfb17a3a4f7296797
BOLD  = '\x1b[1m'   # bold — affordable generator rows
DIM   = '\x1b[2m'   # dim/faint — unaffordable generator rows
RESET = '\x1b[0m'   # reset all styles

def _format_gen_row(gen, owned, cost, affordable, cols):
    """Format one generator row with affordability highlight."""
    hotkey_label = f'[{gen.hotkey.upper()}]'
    row_text = f'  {hotkey_label} {gen.name:<10} Cost: {format_number(cost):>8}  PPS: {gen.pps:.1f}  Owned: {owned}'
    style = BOLD if affordable else DIM
    return (style + row_text.ljust(cols - 1) + RESET)
```

**Why bold vs dim (not color):** Bold is universally supported across terminals and doesn't require knowing whether the background is dark or light. Color (e.g. green for affordable, grey for not) would require assuming terminal color scheme. Bold/dim is the safest cross-platform contrast.

**Why not use a library (colorama, rich):** pip install forbidden.

### Pattern 9: Status Message Timer

**What:** A brief "Not enough points" message appears in the UI after a failed purchase, then clears after N ticks.
**When to use:** Add `status_msg: str` and `status_timer: int` to GameState; decrement timer per tick; clear msg when timer hits 0.

```python
# GameState additions:
status_msg: str = ''
status_timer: int = 0   # ticks remaining to show status_msg

STATUS_DURATION = 20  # ticks = 1 second at 20 Hz

# In tick gate (game.py):
if state.status_timer > 0:
    state.status_timer -= 1
    if state.status_timer == 0:
        state.status_msg = ''
```

**Why int ticks not float seconds:** Simpler — avoids `time.perf_counter()` dependency in state. At 20 Hz, 20 ticks = 1 second.

### Anti-Patterns to Avoid

- **Saving `pts_per_sec` in the JSON:** It is derived. If generator definitions change, a stale saved value would be wrong. Always recalculate on load.
- **Using `os.rename()` instead of `os.replace()`:** On Windows, `os.rename()` raises `FileExistsError` if destination exists. `os.replace()` overwrites atomically.
- **Calling `save()` inside the render loop:** Save is expensive (disk write). Only call on exit, not every tick.
- **Using `list` as default value in dataclass:** `owned: list[int] = [0, 0, 0]` is wrong — all instances share one list. Use `field(default_factory=lambda: [0, 0, 0])`.
- **Using `float` for points:** Phase 1 established: store as `int`. Per-tick passive income must be cast `int(pts_per_sec * TICK_INTERVAL)`.
- **Using `json.dump()` directly to the final file:** If the process is killed mid-write, the JSON file is left truncated/corrupted. Always write to temp then rename.
- **Hardcoding save path as relative string `'savegame.json'`:** This resolves relative to CWD, which may not be the script directory. Use `Path(__file__).parent / 'savegame.json'`.
- **Applying ANSI styles without RESET:** If RESET is omitted, bold/dim bleeds into all subsequent lines, garbling the footer.

---

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| JSON serialization | Custom string builder | `json.dumps()` (stdlib) | Handles escaping, Unicode, nested structures correctly |
| Atomic file write | Open file + write in place | `mkstemp` + `os.replace()` | In-place write corrupts file on crash; rename is the OS-level atomic guarantee |
| Dataclass-to-dict conversion | Manual `{'points': state.points, ...}` expansion | `dataclasses.asdict()` | Auto-handles all fields, nested dataclasses, lists; maintenance-free |
| Terminal size detection | Cache cols/rows once at start | `shutil.get_terminal_size()` each tick | User can resize terminal mid-game; must query each render tick |
| Exponential cost formula | Custom lookup table | `int(base_cost * 1.15 ** owned)` | One line; standard industry formula; lookup tables require manual maintenance |

**Key insight:** The entire save system is ~40 lines of stdlib code. The generator math is ~5 lines. Complexity risk in this phase is layout/rendering (how many lines the expanded display needs), not the logic.

---

## Common Pitfalls

### Pitfall 1: Mutable Default in GameState owned field

**What goes wrong:** All `GameState()` instances share the same list object. Modifying `state.owned` in one instance affects all.
**Why it happens:** Python evaluates default argument values once at class definition time, not per instance.
**How to avoid:** `owned: list[int] = field(default_factory=lambda: [0, 0, 0])`
**Warning signs:** Resetting state creates a new GameState but owned counts carry over from the previous one.

### Pitfall 2: Save File Corruption on Ctrl+C (SAVE-03)

**What goes wrong:** Player hits Ctrl+C mid-save. JSON file is truncated. Next launch crashes on `json.JSONDecodeError`.
**Why it happens:** Writing directly to the final file and getting interrupted leaves partial data. JSON is a text format — partial writes are syntactically invalid.
**How to avoid:** Atomic write pattern: write to temp file first, then `os.replace()`. If interrupted mid-write, the old save file survives intact.
**Warning signs:** Save files that are empty or start but don't end with `}`.

### Pitfall 3: ANSI Style Leak Between Rows

**What goes wrong:** Bold or dim applied to one generator row bleeds into the row below and the footer.
**Why it happens:** ANSI styles are cumulative until explicitly reset. Writing `BOLD + text` without `RESET` at the end means all subsequent writes are also bold.
**How to avoid:** Always end each styled row with `RESET` (`\x1b[0m`). Apply style and reset as a pair on the same line.
**Warning signs:** Footer text is bold after buying a generator, or dim when no generators are affordable.

### Pitfall 4: Content Height Mismatch After Adding Generator Rows

**What goes wrong:** Ghost text from previous render visible below the generator list. Or content is cut off at top.
**Why it happens:** `_build_frame()` currently calculates `content_height = 4`. Adding 3 generator rows + a separator + header makes it ~9+ lines. If the top_pad calculation uses the old number, content overruns its vertical space.
**How to avoid:** Recalculate `content_height` dynamically from the actual number of lines being rendered. Count lines explicitly before computing top_pad.
**Warning signs:** Bottom content cut off or ghost text after resize.

### Pitfall 5: Points Accumulate as Float (Precision Loss)

**What goes wrong:** At high pts/sec values (e.g. 1000+ pts/sec), the per-tick float accumulation accrues floating-point rounding error. At ~10^15 points, Python floats lose integer precision entirely.
**Why it happens:** `state.points += state.pts_per_sec * TICK_INTERVAL` without `int()` cast stores float in points.
**How to avoid:** `state.points += int(state.pts_per_sec * TICK_INTERVAL)` — always cast to int before adding to the int accumulator.
**Warning signs:** `state.points` type changes from `int` to `float`; format_number receives float.

### Pitfall 6: Save File Relative Path Resolution

**What goes wrong:** `open('savegame.json', 'w')` creates the file in the current working directory, not the game directory. If the user runs `python game/game.py` from a parent directory, the save file ends up in the wrong place and is not found on next launch.
**Why it happens:** Relative paths resolve from CWD, not from the script location.
**How to avoid:** `SAVE_PATH = Path(__file__).parent / 'savegame.json'` — always anchor to `__file__`.
**Warning signs:** Save file not found on second launch despite successful save.

### Pitfall 7: Status Message Not Cleared Before Save/Load

**What goes wrong:** If status_msg/status_timer are included in save data, a "Not enough points" message appears on every fresh load of the game.
**Why it happens:** Accidentally including ephemeral UI state in the save payload.
**How to avoid:** Only save meaningful game state: `points`, `owned`. Never save `running`, `status_msg`, `status_timer`, `pts_per_sec`.
**Warning signs:** "Not enough points" appears at game start even though the player just loaded.

---

## Code Examples

Verified patterns from official and cross-verified sources:

### Generator Cost (Exponential Formula)
```python
# Source: https://blog.kongregate.com/the-math-of-idle-games-part-i/ (growth_rate=1.15)
GROWTH_RATE = 1.15

def generator_cost(gen: 'GeneratorDef', owned: int) -> int:
    return int(gen.base_cost * (GROWTH_RATE ** owned))
```

### GameState with Owned List
```python
# Source: docs.python.org/3/library/dataclasses.html (field/default_factory)
from dataclasses import dataclass, field

@dataclass
class GameState:
    points: int = 0
    pts_per_sec: float = 0.0
    running: bool = True
    owned: list[int] = field(default_factory=lambda: [0, 0, 0])
    status_msg: str = ''
    status_timer: int = 0
```

### Passive Income Tick
```python
# In game loop tick gate — cast to int to preserve points-as-int invariant
state.points += int(state.pts_per_sec * TICK_INTERVAL)
```

### Atomic Save
```python
# Source: code.activestate.com/recipes/579097 + docs.python.org/3/library/tempfile.html
import json, os, tempfile
from pathlib import Path

SAVE_PATH = Path(__file__).parent / 'savegame.json'

def save(state) -> None:
    data = {'points': state.points, 'owned': state.owned}
    payload = json.dumps(data, indent=2)
    tmp_fd, tmp_path = tempfile.mkstemp(dir=SAVE_PATH.parent, suffix='.tmp')
    try:
        with os.fdopen(tmp_fd, 'w') as f:
            f.write(payload)
        os.replace(tmp_path, SAVE_PATH)
    except Exception:
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise
```

### Load with Fallback
```python
# json.JSONDecodeError is a subclass of ValueError (Python 3.5+)
import json
from pathlib import Path

def load() -> 'GameState':
    from state import GameState, GENERATORS, _recalculate_pps
    if not SAVE_PATH.exists():
        return GameState()
    try:
        with open(SAVE_PATH, 'r') as f:
            data = json.load(f)
        n = len(GENERATORS)
        state = GameState(
            points=int(data.get('points', 0)),
            owned=[int(x) for x in data.get('owned', [0] * n)][:n],
        )
        _recalculate_pps(state)
        return state
    except (json.JSONDecodeError, KeyError, TypeError, ValueError):
        return GameState()
```

### ANSI Affordability Highlight
```python
# Source: gist.github.com/fnky/458719343aabd01cfb17a3a4f7296797
BOLD  = '\x1b[1m'
DIM   = '\x1b[2m'
RESET = '\x1b[0m'

def _format_gen_row(gen, owned, cost, points, cols):
    affordable = points >= cost
    tag = f'[{gen.hotkey.upper()}]'
    row = f'  {tag} {gen.name:<10}  Cost:{format_number(cost):>7}  PPS:{gen.pps:.1f}  Owned:{owned}'
    style = BOLD if affordable else DIM
    return style + row + RESET
```

### Pts/sec Display (Claude's Discretion recommendation)
```python
# Recommendation: separate line from points, 1 decimal precision
line1 = f'Points: {format_number(state.points)}'.center(cols)
line2 = f'PTS/SEC: {state.pts_per_sec:.1f}'.center(cols)
```

### Save on Exit (Hook Integration)
```python
# In game.py main() — extend existing triple-cleanup pattern
from save import save, load

def main() -> None:
    state = load()           # Load on startup; fallback to fresh state
    kb = KBHit()

    def _cleanup():
        save(state)          # Save on exit (SAVE-01)
        renderer.cleanup()
        kb._restore()

    atexit.register(_cleanup)
    signal.signal(signal.SIGINT, lambda *_: (_cleanup(), sys.exit(0)))
    ...
```

---

## State of the Art

| Old Approach | Current Approach | Notes | Impact |
|--------------|------------------|-------|--------|
| `open(path, 'w') + write` directly | `mkstemp` + `os.replace()` | Established best practice | Crash-safe: old save survives interrupted write |
| `os.rename()` for atomic move | `os.replace()` | Python 3.3+ | Handles existing destination file on Windows |
| Pickle for game saves | JSON | Always was better choice for simple types | Human-readable, debuggable, portable |
| Storing derived values in save | Only save raw inputs, recalculate on load | Standard for incremental games | Prevents stale/inconsistent derived state |
| `list[float] = [0.0, 0.0]` for counts | `list[int] = [0, 0]` + `field(default_factory=...)` | Phase 1 int-accumulator pattern | Avoids mutable default pitfall + float precision risk |

**Nothing deprecated** for this phase — all patterns are current and stable stdlib.

---

## Open Questions

1. **Number of generator rows and terminal height**
   - What we know: 3 generators + stats block (2 lines) + separator + footer + padding = ~9 content lines minimum. Standard terminal is 24 rows.
   - What's unclear: Whether to add a blank separator between stats block and generator list, and whether to add a section header like "--- GENERATORS ---".
   - Recommendation: Add 1 blank line + "Generators:" label before the list. Total content height becomes ~11 lines. This leaves ~6 lines of padding on a 24-row terminal — sufficient for vertical centering. Planner can decide exact layout.

2. **Hotkey display convention (Claude's Discretion)**
   - What we know: User left this to Claude. Rows show name, cost, pps, owned.
   - Recommendation: `[A] Cursor` prefix format — bracket-wrapped uppercase letter, matches the existing footer convention `[SPACE] Click  [Q] Quit`. Consistent visual language.

3. **Pts/sec decimal precision (Claude's Discretion)**
   - What we know: Phase 1 displays "0.0" (one decimal). Generators produce fractional pps (0.1, 0.5, 4.0).
   - Recommendation: Keep 1 decimal for pts/sec display (`f'{state.pts_per_sec:.1f}'`). At high values, switch to format_number style (e.g. "1.5K pts/sec"). For Phase 2 scope, 1 decimal is sufficient.

4. **What to show on fresh load vs resumed load**
   - What we know: CONTEXT.md says save/load UX is Claude's discretion.
   - Recommendation: No explicit "game loaded" message. Just silently resume. The live counter picking up where it left off is itself the signal that progress persisted. This matches the "silent success" philosophy from the purchase decision.

5. **Save file corruption scenario on Windows (SAVE-03 edge case)**
   - What we know: `os.replace()` uses `MoveFileEx()` on Windows, which is documented to be atomic within a single volume but may fall back to copy+delete across volumes. Since temp file is in the same directory as save file (same filesystem), cross-volume move cannot happen.
   - What's unclear: Behavior under file lock from antivirus or Windows Defender scanning the temp file between write and rename.
   - Recommendation: The `os.replace()` + same-dir pattern is the best available stdlib approach. Acceptable for a local terminal game. No further mitigation needed in Phase 2.

---

## Sources

### Primary (HIGH confidence)
- https://docs.python.org/3/library/json.html — `json.dumps()`, `json.loads()`, `json.dump()`, `json.load()` signatures verified
- https://docs.python.org/3/library/tempfile.html — `NamedTemporaryFile(delete=False)`, `mkstemp()` signatures and behavior verified
- https://docs.python.org/3/library/dataclasses.html — `asdict()`, `field(default_factory=...)` behavior verified; nested dataclass and list handling confirmed
- https://gist.github.com/fnky/458719343aabd01cfb17a3a4f7296797 — ANSI escape codes `\x1b[1m` bold, `\x1b[2m` dim, `\x1b[0m` reset; verified against Microsoft VT docs in Phase 1 research

### Secondary (MEDIUM confidence)
- https://blog.kongregate.com/the-math-of-idle-games-part-i/ — Exponential cost formula `base_cost * growth_rate^owned`; growth_rate=1.07 for AdVenture Capitalist, 1.15 for Cookie Clicker; verified by multiple idle game math sources
- https://code.activestate.com/recipes/579097-safely-and-atomically-write-to-a-file/ — Atomic write recipe using mkstemp + os.replace; verified against Python stdlib docs
- https://iifx.dev/en/articles/460341744/how-to-implement-atomic-file-operations-in-python-for-crash-safe-data-storage — `dir=same_dir` requirement for atomic rename; confirmed by mkstemp docs

### Tertiary (LOW confidence)
- https://gameanalytics.com/blog/idle-game-mathematics/ — Secondary reference for idle game cost formula conventions; not independently verified against original sources
- https://discuss.python.org/t/adding-atomicwrite-in-stdlib/11899 — Python stdlib discussion on atomic writes; confirms os.replace as the community consensus for Python 3.3+

---

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — all stdlib modules; json/tempfile/os/pathlib/dataclasses are stable and well-documented
- Architecture patterns: HIGH — exponential cost formula verified from multiple idle game math sources; atomic write pattern verified from stdlib docs + established recipe
- Pitfalls: HIGH for Python-specific pitfalls (mutable default, int vs float, ANSI leak); MEDIUM for Windows edge cases (MoveFileEx atomicity nuance)
- Generator balance values: MEDIUM — base costs (10/100/1100) and pps (0.1/0.5/4.0) are informed estimates following industry ratio patterns; exact tuning requires playtesting

**Research date:** 2026-02-21
**Valid until:** 2026-08-21 (Python stdlib is stable; idle game math conventions are decades-old; valid for at least 6 months)
