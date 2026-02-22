# Phase 5: Achievements - Research

**Researched:** 2026-02-21
**Domain:** Achievement system design for Python terminal idle clicker (stdlib only)
**Confidence:** HIGH

---

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|-----------------|
| RETN-02 | Achievements system with unlock notifications | Define `AchievementDef` frozen dataclass (mirrors `GeneratorDef`/`UpgradeDef` pattern); store unlock state in `GameState.achievements_unlocked: list[bool]`; evaluate triggers each game tick; display unlock notification via the existing `status_msg`/`status_timer` system; persist unlock state in save schema with backward-compatible `.get()` defaults |
</phase_requirements>

---

## Summary

Phase 5 adds an achievement system to the existing Python terminal idle clicker. The game has no external dependencies (stdlib only), so every component must be implemented from scratch using the same dataclass + GameState + game-loop patterns already established in Phases 1-3. No new files are required — achievements fit naturally into the existing five-module layout (`state.py`, `game.py`, `renderer.py`, `save.py`, `utils.py`).

An achievement system has three concerns: (1) **definition** — a catalog of milestones with unique names and unlock conditions, (2) **evaluation** — checking whether an achievement's condition is met every tick, and (3) **notification** — showing the player a message when they first unlock something. The existing codebase already has all three hooks: the `GameState` dataclass holds run state, the game loop tick gate is the natural evaluation site, and the `status_msg`/`status_timer` system already renders timed on-screen notifications. Achievement state (which achievements are unlocked) must be persisted in the save file so players do not lose progress across sessions.

The key design choice for Phase 5 is how to express achievement unlock conditions. The codebase is pure Python with no external dependencies, and the achievement list is static. Using callable predicates — functions that take a `GameState` and return `bool` — is the cleanest approach: no DSL, no eval, no parser. The predicate approach keeps each condition co-located with the achievement definition, makes TDD trivial (just call the predicate with a test state), and adds zero runtime cost for already-unlocked achievements (skip evaluation).

**Primary recommendation:** Implement achievements as a tuple of `AchievementDef` frozen dataclasses in `state.py`, evaluate unchecked predicates in the game loop tick, show notifications via the existing `status_msg` system, persist `achievements_unlocked` in the save file with a backward-compatible default, and render the unlock count in the UI header.

---

## Standard Stack

### Core (no new installs — all stdlib)

| Module | Version | Purpose | Why Standard |
|--------|---------|---------|--------------|
| `dataclasses` | stdlib | `AchievementDef` frozen dataclass | Same pattern as `GeneratorDef` and `UpgradeDef`; already in use |
| `json` | stdlib | Persist `achievements_unlocked` in save schema | Already used in `save.py`; add one key to the existing dict |
| `typing` | stdlib | `Callable[[GameState], bool]` type hint for predicate | Documents contract; no runtime cost |

### Existing (Phases 1-4 — unchanged)

| Module | Purpose |
|--------|---------|
| `state.py` | `GameState`, `GENERATORS`, `UPGRADES`, all constants |
| `game.py` | Game loop tick gate — achievement evaluation site |
| `renderer.py` | `_build_frame()` — achievement count display in UI |
| `save.py` | Atomic JSON save/load — add `achievements_unlocked` key |
| `utils.py` | `format_number()` — for achievement descriptions referencing large thresholds |

**Installation:** No installation required. All new dependencies are Python stdlib.

---

## Architecture Patterns

### Recommended Project Structure (Phase 5 additions)

```
spaceinvader/
├── game.py          # Extend: _check_achievements() called in tick gate
├── state.py         # Extend: AchievementDef + ACHIEVEMENTS constant;
│                    #         GameState.achievements_unlocked list field
├── renderer.py      # Extend: achievement count row in _build_frame()
├── save.py          # Extend: save/load achievements_unlocked with defaults
├── utils.py         # Unchanged
├── input.py         # Unchanged
└── tests/
    ├── test_achievements.py   # NEW: TDD for predicates, unlock logic
    ├── test_upgrades.py       # Unchanged
    ├── test_generators.py     # Unchanged
    └── test_utils.py          # Unchanged
```

### Pattern 1: AchievementDef (Static Config, Callable Predicate)

**What:** A frozen dataclass describing one achievement. The `condition` field is a callable that takes a `GameState` and returns `True` when the achievement should unlock. Instances live in a module-level constant tuple `ACHIEVEMENTS`. Never mutated.
**When to use:** Define in `state.py` alongside `GENERATORS` and `UPGRADES`.

```python
# state.py — analogous to GeneratorDef and UpgradeDef (established pattern)
from dataclasses import dataclass
from typing import Callable

@dataclass(frozen=True)
class AchievementDef:
    id: str                              # unique slug, e.g. 'first_click'
    name: str                            # display name, e.g. 'First Click'
    description: str                     # shown in notification
    condition: Callable[['GameState'], bool]   # predicate; True = should unlock

# field(compare=False) is needed so the callable does not break __eq__/__hash__
# Alternative: use field(compare=False, hash=False) on condition
```

**Why callable predicate rather than enum or string DSL:**
- Predicates are plain Python functions — testable in isolation with any `GameState` value
- Co-located with the definition — no separate condition registry needed
- No eval, no parser, no external library — stdlib only
- Already unlocked? Skip the call entirely (O(1) per unlocked achievement)

**Why `frozen=True`:** Same reason as `GeneratorDef` and `UpgradeDef` — immutable config, safe to use as a constant. Unlock state goes in `GameState.achievements_unlocked`, not in the `AchievementDef`.

**The `field(compare=False)` requirement:** `dataclass(frozen=True)` generates `__eq__` and `__hash__` from all fields. Functions are not hashable in a predictable way across instances. Mark `condition` with `field(compare=False, hash=False)` to exclude it from comparison and hashing. This makes two `AchievementDef` instances with the same `id`/`name`/`description` compare as equal regardless of condition identity.

```python
from dataclasses import dataclass, field
from typing import Callable

@dataclass(frozen=True)
class AchievementDef:
    id: str
    name: str
    description: str
    condition: Callable[['GameState'], bool] = field(compare=False, hash=False)
```

### Pattern 2: ACHIEVEMENTS Constant (with proposed milestone catalog)

**What:** Module-level tuple of `AchievementDef` instances. Defined in `state.py` after `GameState` is declared (predicates reference `GameState` fields). Order determines index in `achievements_unlocked`.
**When to use:** Add to `state.py` after `GameState` class definition.

```python
# state.py — after GameState definition
# Predicates are lambdas referencing GameState fields
ACHIEVEMENTS: tuple = (
    AchievementDef(
        id='first_click',
        name='First Click',
        description='You clicked for the first time!',
        condition=lambda s: s.total_earned >= 1,
    ),
    AchievementDef(
        id='first_generator',
        name='First Generator',
        description='You bought your first generator.',
        condition=lambda s: sum(s.owned) >= 1,
    ),
    AchievementDef(
        id='ten_generators',
        name='Mass Production',
        description='You own 10 generators!',
        condition=lambda s: sum(s.owned) >= 10,
    ),
    AchievementDef(
        id='first_upgrade',
        name='First Upgrade',
        description='You bought your first upgrade.',
        condition=lambda s: any(s.upgrades_bought),
    ),
    AchievementDef(
        id='first_prestige',
        name='Prestige!',
        description='You completed a prestige reset.',
        condition=lambda s: s.prestige_count >= 1,
    ),
    AchievementDef(
        id='earn_1k',
        name='Getting Started',
        description='Earn 1,000 total points.',
        condition=lambda s: s.total_earned >= 1_000,
    ),
    AchievementDef(
        id='earn_1m',
        name='Millionaire',
        description='Earn 1,000,000 total points.',
        condition=lambda s: s.total_earned >= 1_000_000,
    ),
)
```

**Why `total_earned` not `points`:** `total_earned` is a monotonic accumulator — it never goes down. Using `points` for thresholds would mean a player who spent points on generators appears to not qualify. `total_earned` correctly tracks "how much have I produced."

**Why `sum(s.owned)` for generator count:** Sums across all generator types — "own 10 total" is simpler to understand than "own 10 of generator X."

**Why `any(s.upgrades_bought)` for first upgrade:** `upgrades_bought` is a list of booleans; `any()` returns `True` when at least one is `True`.

**Ordering note:** Order matters because `GameState.achievements_unlocked` is a list indexed by position in `ACHIEVEMENTS`. If achievements are ever reordered, existing save files will incorrectly map indices. Always append new achievements at the end; never reorder existing ones.

### Pattern 3: GameState Extension for Achievements

**What:** Add `achievements_unlocked: list[bool]` to `GameState`. One bool per achievement slot; index maps to `ACHIEVEMENTS[i]`.
**When to use:** Extend the existing `GameState` dataclass in `state.py`.

```python
@dataclass
class GameState:
    # --- Phase 1/2/3 fields (unchanged) ---
    points: int = 0
    pts_per_sec: float = 0.0
    running: bool = True
    owned: list = field(default_factory=lambda: [0, 0, 0])
    status_msg: str = ''
    status_timer: int = 0
    upgrades_bought: list = field(default_factory=lambda: [False] * len(UPGRADES))
    click_multiplier: int = 1
    gen_multiplier: float = 1.0
    prestige_count: int = 0
    total_earned: int = 0

    # --- Phase 5 addition ---
    achievements_unlocked: list = field(
        default_factory=lambda: [False] * len(ACHIEVEMENTS)
    )
```

**CRITICAL ordering requirement:** `ACHIEVEMENTS` must be defined BEFORE `GameState` because `GameState.achievements_unlocked` uses `len(ACHIEVEMENTS)` in its `default_factory`. This is the same constraint that required `UPGRADES` to be defined before `GameState` in Phase 3. Therefore `AchievementDef` and `ACHIEVEMENTS` must be placed BEFORE `GameState` in `state.py`.

**But `ACHIEVEMENTS` predicates reference `GameState`...** This is a circular dependency. The solution: define `AchievementDef` and the `ACHIEVEMENTS` tuple before `GameState`, but use forward-reference strings in type hints (e.g., `Callable[['GameState'], bool]`). Python evaluates lambdas lazily — the lambda body is not executed at definition time, only when called. So `lambda s: s.total_earned >= 1` defined before `GameState` is valid as long as `GameState` exists by the time the lambda is first called.

**Resolution order in state.py:**
1. `AchievementDef` dataclass (uses string annotation `'GameState'`)
2. `ACHIEVEMENTS` tuple (lambdas reference `GameState` by name, evaluated lazily)
3. `GameState` dataclass (uses `len(ACHIEVEMENTS)` in default_factory)

### Pattern 4: Achievement Evaluation in Game Loop

**What:** Each tick, check all not-yet-unlocked achievements. When a condition becomes true, mark it unlocked and show a notification.
**When to use:** In the tick gate of `game.py`, after passive income accumulation and before rendering.

```python
# game.py — new function
from state import ACHIEVEMENTS

def _check_achievements(state: GameState) -> None:
    """Evaluate all non-unlocked achievement conditions; notify on first unlock.

    Iterates ACHIEVEMENTS once per tick. Skips already-unlocked entries.
    On first match: sets achievements_unlocked[i] = True, sets status_msg.
    Only one notification shown per tick (first unlocked wins the status slot).
    """
    for i, ach in enumerate(ACHIEVEMENTS):
        if not state.achievements_unlocked[i] and ach.condition(state):
            state.achievements_unlocked[i] = True
            # Only overwrite status if not already showing a message
            if not state.status_msg:
                state.status_msg = f'Achievement: {ach.name}!'
                state.status_timer = STATUS_DURATION * 4   # 4 seconds — important
```

**Placement in _game_loop tick gate:**
```python
# Inside the tick gate (now - last_tick >= TICK_INTERVAL):
partial_points += state.pts_per_sec * TICK_INTERVAL
earned_this_tick = int(partial_points)
partial_points -= earned_this_tick
state.points += earned_this_tick
state.total_earned += earned_this_tick

# Status timer countdown
if state.status_timer > 0:
    state.status_timer -= 1
    if state.status_timer == 0:
        state.status_msg = ''

# Achievement check (after income credited, before render)
_check_achievements(state)

# Render
renderer.render(state)
```

**Why check achievements in the tick gate (not _handle_input):** Some achievements unlock from passive income (e.g., 'earn 1M points' can happen without any keypress). Checking only in `_handle_input` would miss idle-mode unlocks. The tick gate always fires, passive income has already been credited, and state is current.

**Why check after income but before render:** The player sees the achievement notification in the same frame where the condition first becomes true. If checking happened after render, the player would see one frame without the notification.

**Why skip status_msg overwrite when a message is already showing:** Multiple achievements may unlock in the same tick (unlikely but possible — e.g., earning 1K and 1M simultaneously from offline progress). The first one shown is fine; subsequent ones would be lost. This is acceptable — if needed, a notification queue can be added in Phase 6.

**Why `STATUS_DURATION * 4` (4 seconds):** Achievement notifications are rarer and more significant than "Not enough points" messages. 4 seconds gives the player time to read it. Prestige used `STATUS_DURATION * 3` (3 seconds); achievements deserve slightly longer.

**Why "Achievement: {name}!" format:** Short, readable, consistent. Fits the centered terminal UI without truncation for typical achievement names. The description field is available for a future achievement log/panel but is not rendered in Phase 5.

### Pattern 5: Achievement Check at Load (Check All on Startup)

**What:** When the game loads a save, check all achievements against the restored state and mark any that should already be unlocked (defense against achievements added after a save was created).
**When to use:** In `load()` in `save.py` after calling `_recalculate_multipliers` and `_recalculate_pps`.

```python
# save.py — in load(), after _recalculate_pps(state):
from state import ACHIEVEMENTS

def _sync_achievements(state: GameState) -> None:
    """Mark achievements that are already satisfied on load.

    Handles two cases:
    1. New achievements added to ACHIEVEMENTS after a save was made
       (save has fewer True entries than current ACHIEVEMENTS length)
    2. Backward-compat load: achievements_unlocked was not in the save
       (loaded as all-False; this catches up by evaluating current state)
    """
    for i, ach in enumerate(ACHIEVEMENTS):
        if not state.achievements_unlocked[i] and ach.condition(state):
            state.achievements_unlocked[i] = True
    # Note: no status notification here — silent sync, not a live unlock event
```

**Why silent sync on load:** Awarding notifications for already-completed achievements on every game start would be spammy. The save captures what was earned; the sync only handles edge cases (new achievements, corrupted save).

### Pattern 6: Save Schema Extension for Achievements

**What:** Add `achievements_unlocked` to the save payload. Use `.get()` with a default of `[False] * len(ACHIEVEMENTS)` on load for backward compatibility.
**When to use:** Extend `save()` and `load()` in `save.py`.

```python
# save() — add to existing data dict:
data = {
    'points': state.points,
    'owned': state.owned,
    'prestige_count': state.prestige_count,
    'upgrades_bought': state.upgrades_bought,
    'total_earned': state.total_earned,
    'achievements_unlocked': state.achievements_unlocked,   # NEW
}

# load() — add backward-compatible read:
n_ach = len(ACHIEVEMENTS)
state = GameState(
    points=int(data.get('points', 0)),
    owned=[int(x) for x in data.get('owned', [0] * n_gens)][:n_gens],
    prestige_count=int(data.get('prestige_count', 0)),
    upgrades_bought=[bool(x) for x in data.get('upgrades_bought', [False] * n_upgs)][:n_upgs],
    total_earned=int(data.get('total_earned', 0)),
    achievements_unlocked=[bool(x) for x in data.get('achievements_unlocked', [False] * n_ach)][:n_ach],
)
_recalculate_multipliers(state)
_recalculate_pps(state)
_sync_achievements(state)   # Silent catch-up for new achievements
```

**Why `[:n_ach]` slice:** If the save was created with a different number of achievements (fewer, because new ones were added), the slice prevents index errors. Combined with the `.get()` default of `[False] * n_ach`, this handles all length mismatches safely.

**Why `_sync_achievements` is called in load, not during GameState construction:** `GameState` is a plain dataclass; it has no hooks for post-construction logic. Calling `_sync_achievements` explicitly in `load()` after state is built keeps the pattern consistent with how `_recalculate_pps` is handled.

### Pattern 7: Renderer Extension — Achievement Count in UI

**What:** Show the player how many achievements they have unlocked out of the total. A simple counter in the stats block is sufficient for Phase 5.
**When to use:** Extend `_build_frame()` in `renderer.py`.

```python
# In _build_frame() — add after prestige stats line:
ach_count = sum(state.achievements_unlocked)
ach_total = len(state.achievements_unlocked)
line_achievements = f'Achievements: {ach_count}/{ach_total}'.center(cols)

# Add to lines list (stable position — always present):
lines = [
    line_points,
    line_pps,
    line_prestige,
    line_achievements,    # NEW: RETN-02 — achievement counter
    '',
    gen_header,
    *gen_rows,
    ...
]
```

**Why a count, not a list:** Terminal space is limited. A full achievement log would require scrolling logic (not in scope). A count (`3/7`) tells the player they have achievements to discover without cluttering the screen.

**Why always show even at 0/7:** Consistent with how the prestige row always shows even at count=0. The player learns achievements exist from the very first frame.

### Anti-Patterns to Avoid

- **Storing achievement conditions in GameState or the save file:** Conditions are code, not data. They belong in the `AchievementDef` constants, not in saved state.
- **Evaluating all achievements every tick including already-unlocked ones:** Wastes CPU and triggers multiple notifications for achievements that are already done. Skip with `if not state.achievements_unlocked[i]`.
- **Overwriting status_msg unconditionally in `_check_achievements`:** Clobbers "Not enough points" or prestige messages that are currently showing. Check `if not state.status_msg` before overwriting (or respect the timer).
- **Defining ACHIEVEMENTS after GameState:** Causes `len(ACHIEVEMENTS)` to be unavailable when `GameState.achievements_unlocked` `default_factory` is evaluated. Define `AchievementDef` + `ACHIEVEMENTS` before `GameState`.
- **Storing achievement unlock notification messages in the save:** Notifications are ephemeral. Only `achievements_unlocked` (bool list) needs saving.
- **Using `points` instead of `total_earned` in threshold achievements:** `points` is spent on generators and upgrades; `total_earned` is monotonically increasing. "Earn 1M points" should use `total_earned`.
- **Reordering ACHIEVEMENTS between sessions without migrating save files:** Save files index achievements by position. Reordering corrupts which achievements are marked unlocked. Always append new achievements at the end.
- **Checking achievements in `_handle_input` only:** Misses idle-mode unlocks (passive income milestones). Always check in the tick gate where state is fully current.

---

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Notification display | Custom achievement panel / overlay | Existing `status_msg` + `status_timer` system | Already cross-platform, flicker-free, visible; adding a new UI layer requires scroll logic |
| Condition expression | String DSL or eval-based conditions | Lambda predicates in `AchievementDef` | No parser, no eval, directly testable in unittest |
| Achievement catalog | Database or external config file | Module-level `ACHIEVEMENTS` tuple in `state.py` | Consistent with `GENERATORS` and `UPGRADES` patterns; no external deps |
| Save migration | Schema versioning system | `.get()` with defaults + `_sync_achievements()` | Existing pattern from Phases 2-3; handles all length mismatches |
| Achievement listing / log | New scrollable UI section | Simple `count/total` counter in stats row | Keeps terminal layout stable; no scrolling logic needed in Phase 5 |

**Key insight:** The achievement system requires zero new infrastructure. Every component maps to an existing pattern: `AchievementDef` → `UpgradeDef`, `achievements_unlocked` → `upgrades_bought`, `_check_achievements` → `_recalculate_multipliers`, save extension → existing save pattern.

---

## Common Pitfalls

### Pitfall 1: Circular Dependency Between AchievementDef and GameState

**What goes wrong:** `AchievementDef` predicates reference `GameState` fields. If `GameState` is defined before `AchievementDef`, `ACHIEVEMENTS` cannot be in the default_factory. If `ACHIEVEMENTS` is defined after `GameState`, the `default_factory=lambda: [False] * len(ACHIEVEMENTS)` will fail with `NameError: name 'ACHIEVEMENTS' is not defined`.
**Why it happens:** The `default_factory` lambda captures the name `ACHIEVEMENTS` at class-definition time, but the lambda body runs later. The name must resolve at class-definition time.
**How to avoid:** Define `AchievementDef` and `ACHIEVEMENTS` BEFORE `GameState` in `state.py`. Lambda predicate bodies referencing `GameState` are fine because lambdas are evaluated lazily — `GameState` exists by the time any predicate is called.
**Warning signs:** `NameError: name 'ACHIEVEMENTS' is not defined` when importing `state.py`.

### Pitfall 2: Achievement Notification Clobbers Active Status Message

**What goes wrong:** Player gets "Need 500K more pts to prestige" message, immediately earns an achievement passively. The achievement check fires and overwrites the prestige message.
**Why it happens:** `_check_achievements` sets `status_msg` unconditionally without checking whether one is already showing.
**How to avoid:** In `_check_achievements`, check `if not state.status_msg` before setting the achievement notification. The existing message (with its timer) completes, then the achievement will be detected and shown on a later tick only if the condition is still met (which it will be, since achievements are one-way).
**Warning signs:** Prestige or error messages disappear early; players report not seeing "Need X more pts" feedback.

### Pitfall 3: All Achievements Silently Unlock on Every Load (notification spam)

**What goes wrong:** Every time the game loads, the startup achievement sync fires notifications for every already-unlocked achievement.
**Why it happens:** `_sync_achievements` calls the achievement unlock path including the `status_msg` assignment.
**How to avoid:** Keep `_sync_achievements` separate from the live-unlock logic. `_sync_achievements` silently sets `achievements_unlocked[i] = True` without touching `status_msg`. Only `_check_achievements` (called during the game loop) sends notifications.
**Warning signs:** On every launch, 3-5 achievement notifications fire in the first few ticks.

### Pitfall 4: Achievement Index Drift After Adding New Achievements

**What goes wrong:** Developer adds a new achievement at position 0 or 3 (middle of the list). All saves now have their boolean list offset by 1; "First Click" (was index 0) is now "First Generator" (now index 0), corrupting unlock state.
**Why it happens:** `achievements_unlocked` is a positional list, not a dict keyed by `id`. Insertion mid-list shifts all subsequent indices.
**How to avoid:** Always append new achievements at the END of `ACHIEVEMENTS`. Never insert or reorder. If reordering is unavoidable, write a save migration function that reads `id` strings from the save (migration to dict format) — but this is out of scope for Phase 5.
**Warning signs:** Player reports "I lost my First Click achievement but gained a new one I didn't earn."

### Pitfall 5: Checking Achievements in _handle_input Only

**What goes wrong:** Passive income milestones (earn 1K, earn 1M) never trigger because achievements are only checked when the player presses a key.
**Why it happens:** `_handle_input` only runs when there is keyboard input. An idle player earns points passively but never presses keys.
**How to avoid:** Put `_check_achievements(state)` in the tick gate, not in `_handle_input`. The tick fires 20 times per second regardless of input.
**Warning signs:** Players report never unlocking "Millionaire" despite having millions of points.

### Pitfall 6: Save Length Mismatch Crash

**What goes wrong:** Player has a save with `achievements_unlocked: [true, false, true]` (3 items). Developer adds 2 new achievements (total 5). Load creates `GameState` with `achievements_unlocked` of length 3, but `_check_achievements` iterates `ACHIEVEMENTS` which now has 5 entries. Index 3 and 4 access fails.
**Why it happens:** `achievements_unlocked` list is too short after loading a save from a previous version.
**How to avoid:** In `load()`, use `[bool(x) for x in data.get('achievements_unlocked', [False] * n_ach)][:n_ach]`. The `.get()` default handles missing key (old save). The `[:n_ach]` slice handles truncation. But this does NOT pad if the loaded list is shorter than n_ach. Add explicit padding: use `(loaded_list + [False] * n_ach)[:n_ach]` to ensure length is always exactly `n_ach`.
**Warning signs:** `IndexError` on load after adding new achievements.

---

## Code Examples

Verified patterns based on established codebase conventions:

### AchievementDef dataclass

```python
# state.py — place before GameState class definition
from dataclasses import dataclass, field
from typing import Callable

@dataclass(frozen=True)
class AchievementDef:
    id: str
    name: str
    description: str
    condition: Callable[['GameState'], bool] = field(compare=False, hash=False)
```

### ACHIEVEMENTS constant

```python
# state.py — after AchievementDef, before GameState
ACHIEVEMENTS: tuple = (
    AchievementDef('first_click',      'First Click',      'You clicked!',
                   lambda s: s.total_earned >= 1),
    AchievementDef('first_generator',  'First Generator',  'Buy a generator.',
                   lambda s: sum(s.owned) >= 1),
    AchievementDef('ten_generators',   'Mass Production',  '10 generators owned.',
                   lambda s: sum(s.owned) >= 10),
    AchievementDef('first_upgrade',    'Upgrade!',         'Buy an upgrade.',
                   lambda s: any(s.upgrades_bought)),
    AchievementDef('first_prestige',   'Prestige!',        'Prestige once.',
                   lambda s: s.prestige_count >= 1),
    AchievementDef('earn_1k',          'Getting Started',  'Earn 1K total.',
                   lambda s: s.total_earned >= 1_000),
    AchievementDef('earn_1m',          'Millionaire',      'Earn 1M total.',
                   lambda s: s.total_earned >= 1_000_000),
)
```

### GameState extension

```python
# state.py — in GameState, add after existing Phase 3 fields
achievements_unlocked: list = field(
    default_factory=lambda: [False] * len(ACHIEVEMENTS)
)
```

### _check_achievements (game.py)

```python
# game.py
def _check_achievements(state: GameState) -> None:
    """Check all non-unlocked achievements; notify on first new unlock this tick."""
    for i, ach in enumerate(ACHIEVEMENTS):
        if not state.achievements_unlocked[i] and ach.condition(state):
            state.achievements_unlocked[i] = True
            if not state.status_msg:
                state.status_msg = f'Achievement: {ach.name}!'
                state.status_timer = STATUS_DURATION * 4
```

### Placement in _game_loop tick gate (game.py)

```python
# After passive income, after status timer, before renderer.render():
_check_achievements(state)
renderer.render(state)
```

### _sync_achievements on load (save.py)

```python
# save.py — called at end of load() after _recalculate_pps
def _sync_achievements(state: GameState) -> None:
    """Silently mark achievements that are already satisfied. No notifications."""
    for i, ach in enumerate(ACHIEVEMENTS):
        if not state.achievements_unlocked[i] and ach.condition(state):
            state.achievements_unlocked[i] = True
```

### Padded load for achievements_unlocked (save.py)

```python
# save.py — in load(), after other fields
n_ach = len(ACHIEVEMENTS)
raw_ach = [bool(x) for x in data.get('achievements_unlocked', [])]
# Pad to current ACHIEVEMENTS length (handles saves from older versions)
achievements_unlocked = (raw_ach + [False] * n_ach)[:n_ach]

state = GameState(
    ...,
    achievements_unlocked=achievements_unlocked,
)
```

### Achievement counter in renderer (renderer.py)

```python
# renderer.py — in _build_frame(), stats block
ach_count = sum(state.achievements_unlocked)
ach_total = len(state.achievements_unlocked)
line_achievements = f'Achievements: {ach_count}/{ach_total}'.center(cols)
```

### TDD test patterns for achievements (tests/test_achievements.py)

```python
# tests/test_achievements.py
import unittest
import sys, os
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from state import GameState, ACHIEVEMENTS, AchievementDef

class TestAchievementDef(unittest.TestCase):
    def test_achievement_def_is_frozen(self):
        ach = ACHIEVEMENTS[0]
        with self.assertRaises((AttributeError, TypeError)):
            ach.name = 'changed'

    def test_first_click_triggers_at_total_earned_one(self):
        s = GameState()
        s.total_earned = 1
        ach = next(a for a in ACHIEVEMENTS if a.id == 'first_click')
        self.assertTrue(ach.condition(s))

    def test_first_click_does_not_trigger_at_zero(self):
        s = GameState()
        ach = next(a for a in ACHIEVEMENTS if a.id == 'first_click')
        self.assertFalse(ach.condition(s))

    def test_first_generator_triggers_when_owned_sum_one(self):
        s = GameState()
        s.owned[0] = 1
        ach = next(a for a in ACHIEVEMENTS if a.id == 'first_generator')
        self.assertTrue(ach.condition(s))

    def test_achievements_unlocked_defaults_to_all_false(self):
        s = GameState()
        self.assertEqual(s.achievements_unlocked, [False] * len(ACHIEVEMENTS))
```

---

## State of the Art

| Old Approach | Current Approach | Notes | Impact |
|--------------|------------------|-------|--------|
| Achievement conditions stored as strings/JSON | Callable predicates in frozen dataclass | No parser needed; directly testable | Cleaner code; standard Python pattern |
| Separate achievement file/module | Definitions in state.py alongside other constants | Consistent with GENERATORS / UPGRADES pattern | Reduces file count; predictable location |
| Achievement notification as separate overlay | Reuse existing status_msg / status_timer system | Avoids new rendering complexity | Zero new UI infrastructure required |
| Dict-keyed achievement state (`{id: bool}`) | List-of-bool indexed by ACHIEVEMENTS position | Simpler save format; same as upgrades_bought pattern | Consistent; backward-compat padding is easy |
| Checking achievements every input event | Checking in tick gate (20 Hz) | Catches passive unlocks; consistent timing | Correct for idle game; input-independent |

---

## Open Questions

1. **How many achievements to ship in Phase 5**
   - What we know: RETN-02 says "achievements system with unlock notifications" — no count specified. The proposed 7 covers the main game events (click, generators, upgrades, prestige, point milestones).
   - What's unclear: Whether user has a preference for more or fewer achievements.
   - Recommendation: Ship 7 achievements (see ACHIEVEMENTS constant above). Covers all main game milestones. Easy to add more later by appending to the tuple.

2. **Notification queue vs. first-one-wins**
   - What we know: Multiple achievements can unlock simultaneously (e.g., "First Click" and "Getting Started" both trigger when `total_earned` first hits 1 from a click). Current design shows only the first (no-overwrite rule).
   - What's unclear: Whether losing a simultaneous unlock notification is acceptable.
   - Recommendation: First-one-wins is fine for Phase 5. A queue can be added in Phase 6 if needed. In practice, simultaneous unlocks are rare (click milestones are spaced 1, 1K, 1M apart; not likely to hit two in one tick except on the very first click).

3. **Whether `total_earned` should track all-time (across prestiges)**
   - What we know: Currently `total_earned` resets on prestige (tracks current run only). The "Millionaire" achievement triggers at `total_earned >= 1_000_000`. After prestige, if the player reaches 1M again in a new run, the achievement re-fires — but it was already marked unlocked, so the check skips it.
   - What's unclear: Whether an "all-time points earned" accumulator would be useful for future achievements (e.g., "Earn 100M total across all runs").
   - Recommendation: Do NOT add an all-time accumulator in Phase 5. The existing `total_earned` is sufficient for the proposed achievements. If all-time tracking is needed for Phase 6, add a `lifetime_earned` field then.

4. **Achievement `description` field display**
   - What we know: Phase 5 renders only a count (`3/7`). The `description` field in `AchievementDef` is defined but not displayed.
   - What's unclear: Whether the user wants the notification to show the description or just the name.
   - Recommendation: Show `f'Achievement: {ach.name}!'` in the status bar. The description is available for a future achievement log but the status bar is too brief for long descriptions. Keep descriptions for documentation purposes.

---

## Sources

### Primary (HIGH confidence)

- Existing codebase — direct inspection of `state.py`, `game.py`, `renderer.py`, `save.py` (all 4 modules read in full this session)
- Phase 3 RESEARCH.md — established patterns being extended (frozen dataclass, GameState fields, save schema, renderer extension)
- Python stdlib `dataclasses` documentation — `field(compare=False, hash=False)` for non-comparable fields; `frozen=True` for immutable configs; `default_factory` for mutable defaults

### Secondary (MEDIUM confidence)

- Idle game achievement design conventions — milestone-based unlocks (first click, first generator, first prestige, point thresholds) are standard across the genre (Cookie Clicker, AdVenture Capitalist, etc.). Pattern is consistent across multiple references. Not independently verified via official source in this session but is direct observation of genre conventions.
- Python callable-as-predicate pattern — standard Python; verified against own knowledge of the language's evaluation model (lazy lambda bodies, name resolution at call time).

### Tertiary (LOW confidence)

- Notification duration (`STATUS_DURATION * 4`) — informed estimate based on existing convention (`STATUS_DURATION * 3` for prestige). Requires playtesting to validate "long enough to read" without being annoying.
- Achievement milestone counts (7 achievements) — reasonable starting set, not validated against user preference.

---

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — all stdlib; direct extension of Phase 3 patterns with zero new dependencies
- Architecture patterns: HIGH — AchievementDef/achievements_unlocked/save extension are direct analogs of verified Phase 3 patterns
- Achievement catalog (proposed set of 7): MEDIUM — covers main game events; user may want more/fewer
- Circular dependency resolution (ordering in state.py): HIGH — Python lambda evaluation is lazy; verified against language semantics
- Notification duration: LOW — estimated from existing conventions; requires playtesting

**Research date:** 2026-02-21
**Valid until:** 2026-08-21 (Python stdlib is stable; pattern is an extension of existing code with no external dependencies)
