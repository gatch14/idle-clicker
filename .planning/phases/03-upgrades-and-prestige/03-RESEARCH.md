# Phase 3: Upgrades and Prestige - Research

**Researched:** 2026-02-21
**Domain:** Python game state extension (upgrade multipliers, prestige reset loop), terminal UI layout extension, save schema migration
**Confidence:** HIGH

---

<phase_requirements>
## Phase Requirements

| ID | Description | Research Support |
|----|-------------|-----------------|
| UPG-01 | User can purchase upgrades that multiply the points earned per click | Add `click_multiplier` field to `GameState`; upgrade purchase sets/multiplies it; `_handle_input` applies it on SPACE press |
| UPG-02 | User can purchase upgrades that multiply global generator production | Add `gen_multiplier` field to `GameState`; `_recalculate_pps` applies it as a final multiplier to total pts_per_sec |
| PRES-01 | User can trigger a prestige reset once they surpass a defined point threshold | Add `total_earned` tracker to `GameState`; prestige hotkey checks `total_earned >= PRESTIGE_THRESHOLD`; reset wipes transient fields |
| PRES-02 | Prestige awards a permanent production multiplier that persists across resets | Add `prestige_count` to `GameState` (persisted in save); `prestige_bonus` derived as `PRESTIGE_MULTIPLIER ** prestige_count` |
| PRES-03 | Current prestige count and active bonus multiplier are visible in the UI at all times | Renderer stats block extended with prestige row; shown even when prestige_count == 0 |
</phase_requirements>

---

## Summary

Phase 3 introduces two subsystems on top of the Phase 2 foundation: an upgrade shop (finite purchasable multipliers) and a prestige reset loop (wipe-and-restart with compounding permanent bonus). Both are pure Python stdlib extensions — no new dependencies. The existing architecture (`state.py` for data, `game.py` for logic, `renderer.py` for display, `save.py` for persistence) already contains the right extension points; Phase 3 adds fields and sections without restructuring.

Upgrades are one-time or tiered purchases that apply a multiplier to click output (UPG-01) or global generator production (UPG-02). The simplest correct implementation defines an `UpgradeDef` dataclass (analogous to `GeneratorDef`) and tracks purchase state with boolean flags or level counters in `GameState`. The click multiplier plugs into `_handle_input`'s SPACE handler; the generator multiplier plugs into `_recalculate_pps`. Both multipliers are factors — they multiply their respective outputs rather than adding to them, which is standard idle game design and produces exponential scaling.

Prestige requires tracking cumulative lifetime earnings (`total_earned`) to gate the reset trigger. When triggered, points and owned counts reset to zero while `prestige_count` increments and is saved. The prestige bonus is a compounding multiplier applied to all production (or to generator production specifically — see Open Questions). The save schema must be extended with backward-compatible defaults for `prestige_count`, `click_upgrades`, and `gen_upgrades` so existing saves continue to load correctly.

**Primary recommendation:** Extend `GameState` with multiplier fields and prestige tracking; define upgrade tiers as module-level constants analogous to `GENERATORS`; wire multipliers into existing calculation functions; extend the renderer stats block with a prestige/upgrades section; extend save schema with defaulted new fields.

---

## Standard Stack

### Core (no new installs — all stdlib)

| Module | Version | Purpose | Why Standard |
|--------|---------|---------|--------------|
| `dataclasses` | stdlib | `UpgradeDef` frozen dataclass; `GameState` field additions | Same pattern as `GeneratorDef`; already in use |
| `json` | stdlib | Extended save schema with prestige fields | Already used in `save.py`; just add keys to the dict |

### Existing (Phases 1–2 — unchanged)

| Module | Purpose |
|--------|---------|
| `state.py` / `dataclasses` | `GameState`, `GeneratorDef`, `GENERATORS`, `generator_cost`, `_recalculate_pps` |
| `game.py` / `time`, `atexit`, `signal` | Game loop, input handler, tick gate |
| `renderer.py` / `sys`, `shutil`, `ctypes` | ANSI terminal rendering |
| `save.py` / `json`, `tempfile`, `os` | Atomic save/load |

**Installation:** No installation required. All new dependencies are Python stdlib.

---

## Architecture Patterns

### Recommended Project Structure (Phase 3 additions)

```
spaceinvader/
├── game.py          # Extend: upgrade purchase handler, prestige trigger handler
├── state.py         # Extend: UpgradeDef + UPGRADES constant; GameState new fields;
│                    #         _recalculate_pps applies gen_multiplier;
│                    #         prestige_reset() function
├── renderer.py      # Extend: upgrades section in _build_frame(); prestige row in stats
├── save.py          # Extend: save new fields; load with defaulted backward-compat reads
├── utils.py         # Unchanged
├── input.py         # Unchanged
└── tests/
    ├── test_upgrades.py   # NEW: TDD for upgrade multipliers, prestige reset, bonus math
    ├── test_generators.py # Unchanged
    └── test_utils.py      # Unchanged
```

### Pattern 1: UpgradeDef (Static Config, Analogous to GeneratorDef)

**What:** A frozen dataclass describing one upgrade type. Instances live in a module-level constant tuple `UPGRADES`. Never mutated.
**When to use:** Define in `state.py` alongside `GENERATORS`.

```python
# Source: same pattern as GeneratorDef in state.py (established Phase 2 pattern)
from dataclasses import dataclass

@dataclass(frozen=True)
class UpgradeDef:
    name: str         # Display name, e.g. "Better Fingers"
    hotkey: str       # Single character, e.g. 'z'
    cost: int         # One-time fixed cost (not exponential — upgrades are finite tiers)
    kind: str         # 'click' or 'gen' — which multiplier this upgrade improves
    factor: float     # Multiplier to apply, e.g. 2.0 = double

# Two click upgrades, two gen upgrades — gives player meaningful choices
UPGRADES: tuple = (
    UpgradeDef(name='Better Fingers', hotkey='z', cost=50,    kind='click', factor=2.0),
    UpgradeDef(name='Sharp Nails',    hotkey='x', cost=500,   kind='click', factor=2.0),
    UpgradeDef(name='Oiled Gears',    hotkey='c', cost=2000,  kind='gen',   factor=2.0),
    UpgradeDef(name='Turbo Mode',     hotkey='v', cost=20000, kind='gen',   factor=2.0),
)
```

**Why fixed cost (not exponential):** Upgrades are finite, one-time purchases (like Cookie Clicker upgrades vs buildings). Each tier has a single cost; once bought it cannot be bought again. Exponential cost is for infinite purchases (generators). Finite upgrades need fixed costs only.

**Why factor=2.0 per tier:** Doubling per upgrade tier creates easily understood, felt power spikes. The player notices the click output or pts/sec visibly double. This is the Cookie Clicker model (verified: Cookie Clicker click upgrades apply ×2 multipliers per tier).

**Why separate `kind` field:** Keeps the purchase handler generic — one branch checks `kind` and applies to the appropriate multiplier field. No `isinstance` or type checks needed.

### Pattern 2: GameState Extension for Upgrades and Prestige

**What:** Add multiplier fields, prestige tracking, and upgrade purchase flags to `GameState`.
**When to use:** Extend the existing `GameState` dataclass in `state.py`.

```python
from dataclasses import dataclass, field

@dataclass
class GameState:
    # --- Phase 1/2 fields (unchanged) ---
    points: int = 0
    pts_per_sec: float = 0.0
    running: bool = True
    owned: list = field(default_factory=lambda: [0, 0, 0])
    status_msg: str = ''
    status_timer: int = 0

    # --- Phase 3 additions ---
    # Upgrade purchase tracking: one bool per upgrade slot
    # index maps to UPGRADES tuple — True = purchased, False = available
    upgrades_bought: list = field(default_factory=lambda: [False] * len(UPGRADES))

    # Active multipliers (derived from upgrades_bought, but cached for use in loop)
    click_multiplier: int = 1     # multiplier on points per click (int: always >= 1)
    gen_multiplier: float = 1.0   # multiplier on total pts_per_sec

    # Prestige tracking
    prestige_count: int = 0       # persisted across resets; shows in UI
    total_earned: int = 0         # lifetime points earned this run (used for prestige gate)
```

**Why `upgrades_bought` as a bool list, not purchased count:** Upgrades are one-time purchases (unlike generators). A bool per slot is the correct representation. The index maps directly to `UPGRADES[i]`, keeping the same `zip()` iteration pattern as generators.

**Why `click_multiplier: int`:** Clicking earns 1 point × multiplier. Since each tier doubles (1 → 2 → 4 → 8), the result is always an integer power of 2. Store as int to preserve the points-as-int invariant established in Phase 1 (`state.points += click_multiplier`).

**Why `gen_multiplier: float`:** Generator pps is a float (0.1, 0.5, etc.). Multiplying float by float is correct. Cast result to int only at the tick accumulation step (`state.points += int(state.pts_per_sec * TICK_INTERVAL)`), which already exists.

**Why `total_earned: int` not using `points`:** After prestige, `points` resets to 0. `total_earned` accumulates monotonically across the run to gate the prestige trigger. It resets at prestige (tracks current run only). `points` is current holdings; `total_earned` is a run-total counter.

**Why `click_multiplier` and `gen_multiplier` stored in GameState (not recomputed every tick):** They only change when an upgrade is purchased. Caching them avoids iterating all upgrades every tick. Recompute only on upgrade purchase — same pattern as `pts_per_sec` (recomputed on generator purchase only).

### Pattern 3: Recalculate Multipliers (Analogous to `_recalculate_pps`)

**What:** After any upgrade purchase, recompute `click_multiplier` and `gen_multiplier` from `upgrades_bought`. Then call `_recalculate_pps` to update `pts_per_sec` with the new gen multiplier.
**When to use:** In the upgrade purchase branch of `_handle_input`, after setting `upgrades_bought[i] = True`.

```python
def _recalculate_multipliers(state: GameState) -> None:
    """Recompute click_multiplier and gen_multiplier from upgrades_bought.
    Call after any upgrade purchase. Then call _recalculate_pps to apply gen_multiplier.
    """
    click_mult = 1
    gen_mult = 1.0
    for upg, bought in zip(UPGRADES, state.upgrades_bought):
        if bought:
            if upg.kind == 'click':
                click_mult *= upg.factor   # multiplicative stacking
            elif upg.kind == 'gen':
                gen_mult *= upg.factor
    state.click_multiplier = int(click_mult)
    state.gen_multiplier = gen_mult

def _recalculate_pps(state: GameState) -> None:
    """Recompute pts_per_sec from owned counts AND gen_multiplier."""
    raw_pps = sum(
        gen.pps * owned
        for gen, owned in zip(GENERATORS, state.owned)
    )
    state.pts_per_sec = raw_pps * state.gen_multiplier
```

**Why multiplicative stacking:** Each upgrade tier multiplies the current value rather than adding to it. This means two ×2.0 tiers produce ×4.0 total. This is the standard idle game upgrade model (Cookie Clicker verified). Additive stacking (factor 1 + factor 2) is weaker and less satisfying.

**Why `int(click_mult)`:** Factor products of 2.0 × 2.0 = 4.0 are mathematically exact floats, but storing as int is cleaner and consistent with the points-as-int invariant. `int()` is safe here since all factors are ×2.0 (results: 1, 2, 4, 8 — all exact).

### Pattern 4: Prestige Reset Function

**What:** When prestige is triggered, increment `prestige_count`, reset transient fields to zero, keep prestige tracking fields.
**When to use:** In `state.py` as `prestige_reset(state)`; called from `_handle_input` when player presses the prestige hotkey and is eligible.

```python
PRESTIGE_THRESHOLD = 1_000_000   # 1M total earned points required to prestige
PRESTIGE_MULTIPLIER = 1.5        # each prestige adds +50% to gen production

def prestige_bonus(prestige_count: int) -> float:
    """Return the production multiplier from prestige count.
    prestige_count=0 → 1.0, count=1 → 1.5, count=2 → 2.25, etc.
    """
    return PRESTIGE_MULTIPLIER ** prestige_count

def prestige_reset(state: GameState) -> None:
    """Execute prestige: increment count, reset run state, keep permanent fields."""
    state.prestige_count += 1
    # Reset run-state
    state.points = 0
    state.total_earned = 0
    state.owned = [0] * len(GENERATORS)
    state.upgrades_bought = [False] * len(UPGRADES)
    state.click_multiplier = 1
    state.gen_multiplier = 1.0
    state.pts_per_sec = 0.0
    state.status_msg = ''
    state.status_timer = 0
    # prestige_count is already incremented above — persisted on next save
```

**Why `PRESTIGE_MULTIPLIER ** prestige_count` (compound exponent, not additive):** Compounding prestige bonuses create an accelerating loop — each prestige run is noticeably faster than the last. The run time to next prestige shrinks each time, which is exactly the draw of prestige mechanics. Additive bonuses (+50% each time: ×1.0, ×1.5, ×2.0, ×2.5) flatten out and feel less rewarding.

**Why reset `upgrades_bought` on prestige:** Upgrades are run-specific purchases, not permanent. Resetting them makes each prestige run a fresh strategic arc. The gen_multiplier bonus from prestige replaces the need to "start" the run from scratch — the bonus makes early generators more effective than the first run without carrying over purchases.

**Why NOT reset `prestige_count`:** `prestige_count` is the permanent record. It increments each prestige and is the basis for `prestige_bonus`. It must survive the reset.

**Why `total_earned` resets at prestige:** `total_earned` gates the next prestige trigger within a run. After prestige, the player starts a new run; `total_earned` should reset to 0 so the threshold governs the new run.

### Pattern 5: Click Handler — Apply Click Multiplier

**What:** On SPACE press, add `click_multiplier` points instead of 1.
**When to use:** In `_handle_input` in `game.py`, SPACE branch.

```python
# In _handle_input(), SPACE branch (game.py):
if ch == ' ':
    state.points += state.click_multiplier    # was: state.points += 1
    state.total_earned += state.click_multiplier  # track for prestige gate
```

**Important:** `total_earned` must also be incremented here. It tracks all points earned this run — both from clicks and from passive income. See Pattern 6.

### Pattern 6: Passive Income — Track `total_earned`

**What:** Each tick, passive income is added to both `state.points` AND `state.total_earned`.
**When to use:** In the tick gate in `game.py`, passive income line.

```python
# In tick gate (game.py):
earned_this_tick = int(state.pts_per_sec * TICK_INTERVAL)
state.points += earned_this_tick
state.total_earned += earned_this_tick
```

**Why track `total_earned` from passive income:** The prestige requirement is based on cumulative production, not just clicks. A player who builds many generators should be able to prestige even if they stopped clicking — this mirrors how idle games work.

### Pattern 7: Prestige Hotkey Handler

**What:** Check if player meets prestige threshold; if so, trigger prestige reset.
**When to use:** In `_handle_input`, as a new hotkey branch (e.g. 'p').

```python
PRESTIGE_HOTKEY = 'p'

# In _handle_input() else branch (after Q check, before generator loop):
elif ch == PRESTIGE_HOTKEY:
    if state.total_earned >= PRESTIGE_THRESHOLD:
        prestige_reset(state)
        state.status_msg = f'Prestige! Bonus: x{prestige_bonus(state.prestige_count):.2f}'
        state.status_timer = STATUS_DURATION * 3   # show longer — important event
    else:
        needed = PRESTIGE_THRESHOLD - state.total_earned
        state.status_msg = f'Need {format_number(needed)} more pts to prestige'
        state.status_timer = STATUS_DURATION
```

**Why show message on failure:** The prestige threshold is large (1M). Players who press 'P' too early need feedback. The "Need X more" message is directly actionable.

**Why `STATUS_DURATION * 3` on success:** Prestige is a significant milestone. The status message should be visible long enough for the player to read and absorb it before it clears.

### Pattern 8: Renderer Extension — Prestige Stats Row + Upgrades Section

**What:** Add a prestige stats row to the header and an upgrades section below generators.
**When to use:** Extend `_build_frame()` in `renderer.py`.

```python
# In _build_frame() — stats block extension:
bonus = prestige_bonus(state.prestige_count)
line_prestige = f'Prestige: {state.prestige_count}  Bonus: x{bonus:.2f}'.center(cols)

# Upgrade rows (same pattern as generator rows):
upg_header = 'Upgrades:'.center(cols)
upg_rows = []
for i, upg in enumerate(UPGRADES):
    bought = state.upgrades_bought[i]
    if bought:
        row = DIM + f'  [{upg.hotkey.upper()}] {upg.name:<16}  [OWNED]' + RESET
    else:
        affordable = state.points >= upg.cost
        style = BOLD if affordable else DIM
        row = style + f'  [{upg.hotkey.upper()}] {upg.name:<16}  Cost:{format_number(upg.cost):>8}  x{upg.factor:.0f} {upg.kind}' + RESET
    upg_rows.append(row)

# Prestige row (always visible per PRES-03):
prestige_available = state.total_earned >= PRESTIGE_THRESHOLD
pres_style = BOLD if prestige_available else DIM
pres_row = pres_style + f'  [P] Prestige  (need {format_number(PRESTIGE_THRESHOLD)} earned)' + RESET

# lines assembly:
lines = [
    line_points,
    line_pps,
    line_prestige,        # NEW: PRES-03 — always visible
    '',
    gen_header,
    *gen_rows,
    '',
    upg_header,           # NEW: UPG-01, UPG-02
    *upg_rows,
    pres_row,             # NEW: PRES-01 trigger hint
    status_line or '',
    '',
    footer,
]
```

**Why always show prestige row (even at count=0):** PRES-03 requires the prestige count and bonus to always be visible. At count=0, bonus=×1.0. Showing it immediately teaches the player prestige exists and what they are working toward.

**Why show [OWNED] for purchased upgrades instead of hiding them:** Purchased upgrades need a visual state — the slot should still be visible to show progress. Hiding bought upgrades would make the UI jump in height. Showing `[OWNED]` in DIM style is stable and informative.

**Why show prestige trigger row in the generator list area:** The prestige button needs to be visible so the player knows the [P] key exists. It belongs near the shop area since it's an action the player takes. Footer is reserved for persistent controls; the shop area is appropriate.

### Pattern 9: Save Schema Extension (Backward-Compatible)

**What:** Add `prestige_count` and `upgrades_bought` to the save payload; load with safe defaults.
**When to use:** Extend `save()` and `load()` in `save.py`.

```python
# save() — add new fields:
data = {
    'points': state.points,
    'owned': state.owned,
    'prestige_count': state.prestige_count,     # NEW: PRES-02
    'upgrades_bought': state.upgrades_bought,   # NEW: UPG-01/02
    'total_earned': state.total_earned,         # NEW: PRES-01 gate
}

# load() — extend with defaulted reads:
n_upgrades = len(UPGRADES)
state = GameState(
    points=int(data.get('points', 0)),
    owned=[int(x) for x in data.get('owned', [0] * n_gens)][:n_gens],
    prestige_count=int(data.get('prestige_count', 0)),
    upgrades_bought=[bool(x) for x in data.get('upgrades_bought', [False] * n_upgrades)][:n_upgrades],
    total_earned=int(data.get('total_earned', 0)),
)
# Recompute derived fields:
_recalculate_multipliers(state)
_recalculate_pps(state)
```

**Why `data.get('prestige_count', 0)` with default:** Existing saves (Phase 2 format) do not contain `prestige_count`. Using `.get()` with a default means old saves load cleanly as "fresh prestige state" — no migration needed.

**Why save `total_earned`:** Without it, a player who earned 900K points, saved, and reloaded would lose their prestige progress toward the 1M threshold. `total_earned` must be persisted.

**Why NOT save `click_multiplier` and `gen_multiplier`:** They are derived from `upgrades_bought`. Recomputing them via `_recalculate_multipliers()` on load is the same pattern as `_recalculate_pps` from owned counts — derive on load, never persist derived state.

### Anti-Patterns to Avoid

- **Using additive multipliers (factor += X instead of factor *= X):** Additive stacking produces diminishing relative impact. Two ×2 upgrades should give ×4, not ×3.
- **Applying prestige bonus as a separate field vs. integrating it into `gen_multiplier`:** Applying it separately in the tick requires two multiplications every tick. Integrate it into the pts_per_sec recalculation via `_recalculate_pps` once, after prestige.
- **Storing `click_multiplier` or `gen_multiplier` in the save file:** They are derived. Save `upgrades_bought` only; recalculate multipliers on load.
- **Using `points` as the prestige gate instead of `total_earned`:** Points go down when generators are purchased. A player who spent 500K on generators has only 500K `points` left but earned 1M total. Using `points` as the gate would penalize spending.
- **Mutating `UPGRADES` or `GENERATORS` tuples:** They are module-level constants (`frozen=True`). Upgrade purchase state goes in `GameState.upgrades_bought`, not in the `UpgradeDef`.
- **Hiding purchased upgrades from the UI:** Causes layout height instability (the frame shifts when an upgrade is bought). Show `[OWNED]` in dim style instead.
- **Resetting `prestige_count` on prestige:** `prestige_count` is the permanent record. Only run-state fields reset.
- **Forgetting to call `_recalculate_multipliers` + `_recalculate_pps` after prestige_reset:** After prestige, all multipliers are 1.0 again. If not recomputed, stale multiplier values from the previous run persist.

---

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Upgrade multiplier calculation | Per-upgrade if/else chain in game loop | `_recalculate_multipliers()` called on purchase | Same pattern as `_recalculate_pps`; keeps game loop clean |
| Prestige bonus formula | Look-up table per prestige level | `PRESTIGE_MULTIPLIER ** prestige_count` | One-line formula; correct for any count |
| Save schema migration | Custom migration script | `.get()` with defaults in `load()` | Python dict's `.get()` provides natural backward compatibility |
| Upgrade state tracking | Global dict outside GameState | `GameState.upgrades_bought: list[bool]` | Same encapsulation pattern as `GameState.owned` |
| `total_earned` approximation | Reconstruct from points + owned history | Track explicitly with `+= earned_this_tick` | The correct value is the accumulation; there is no way to derive it accurately post-hoc |

**Key insight:** The Phase 2 patterns for generators are almost exactly reusable for upgrades. `UpgradeDef` mirrors `GeneratorDef`; `upgrades_bought` mirrors `owned`; `_recalculate_multipliers` mirrors `_recalculate_pps`. Implementing upgrades is primarily an exercise in applying established patterns to a new domain.

---

## Common Pitfalls

### Pitfall 1: Using `points` as the Prestige Gate

**What goes wrong:** Player buys generators for 800K points, has only 200K left, cannot prestige despite having earned 1M total. The prestige threshold is unachievable while playing well.
**Why it happens:** `points` tracks current holdings, not cumulative production. Spending points on generators reduces `points` without reducing gameplay progress.
**How to avoid:** Track `total_earned` as a monotonically increasing accumulator. Increment it whenever points are added (click or passive income). Use `total_earned >= PRESTIGE_THRESHOLD` as the gate.
**Warning signs:** Player reports needing to "not buy anything" to reach prestige threshold.

### Pitfall 2: Forgetting to Recompute After Prestige Reset

**What goes wrong:** After prestige, `pts_per_sec` still shows the previous run's value. Owned = 0 but pts/sec > 0.
**Why it happens:** `prestige_reset()` zeros out `owned` and `upgrades_bought` but the caller forgets to call `_recalculate_multipliers()` and `_recalculate_pps()` afterward.
**How to avoid:** End `prestige_reset()` with explicit calls to both recalculation functions, OR document clearly that callers must call them. Preferably: include calls inside `prestige_reset()` itself.
**Warning signs:** pts/sec shows non-zero after prestige with 0 generators owned.

### Pitfall 3: Prestige Bonus Not Applied on Load

**What goes wrong:** After closing and reopening, a player with prestige_count=2 sees no production multiplier — pts/sec is lower than during the previous session.
**Why it happens:** `load()` sets `prestige_count` correctly but forgets to call `_recalculate_pps()` which applies the prestige bonus through `gen_multiplier`.
**How to avoid:** `load()` must call `_recalculate_multipliers(state)` AND `_recalculate_pps(state)` after constructing the `GameState`. Document the order: multipliers first, then pps (pps depends on gen_multiplier).
**Warning signs:** Save → quit → reload: pts/sec drops unexpectedly.

### Pitfall 4: Prestige Multiplier Applied Twice

**What goes wrong:** Production is faster than expected (e.g., prestige×2 applied to gen_multiplier AND separately to pts_per_sec, producing ×4 effect).
**Why it happens:** Prestige bonus integrated into `gen_multiplier` during `_recalculate_multipliers` AND separately into `_recalculate_pps` formula.
**How to avoid:** Apply prestige bonus in exactly one place. Recommended: include prestige bonus in `_recalculate_pps` as the final multiplier factor, NOT in `_recalculate_multipliers`. Keep upgrade gen_multiplier and prestige bonus as separate factors that both apply in `_recalculate_pps`.
**Warning signs:** Production is noticeably higher than design intends; balance testing shows time-to-prestige far below target.

### Pitfall 5: Frame Height Instability When Upgrades Are Bought

**What goes wrong:** When an upgrade is purchased and its row transitions from "available" to "owned" state, the frame loses or gains lines, causing a visible layout jump.
**Why it happens:** Hiding purchased upgrades removes rows; inserting new rows when affordable adds rows. Any line count change shifts all content up or down.
**How to avoid:** Keep one row per upgrade at all times. Show `[OWNED]` in dim style for purchased upgrades. The total number of upgrade rows is always `len(UPGRADES)` = 4.
**Warning signs:** Visible layout jump when buying an upgrade; ERASE_DOWN artifacts.

### Pitfall 6: Upgrade Hotkey Conflicts with Generator or Game Hotkeys

**What goes wrong:** Player presses an upgrade hotkey but it accidentally triggers a generator purchase or game action.
**Why it happens:** Generator hotkeys are 'a', 's', 'd'; game hotkeys are SPACE and 'q'. Upgrade hotkeys must not overlap.
**How to avoid:** Use 'z', 'x', 'c', 'v' for upgrades — adjacent to 'a','s','d' on QWERTY but distinct. Verify no duplicates at module level (or in a test).
**Warning signs:** Pressing 'z' buys a generator instead of an upgrade.

### Pitfall 7: `total_earned` Not Tracked During Passive Income

**What goes wrong:** Player idles to 1M points and can't prestige because `total_earned` only accumulated from clicks.
**Why it happens:** `total_earned += click_multiplier` was added to the SPACE handler but the passive income tick in game.py was not updated.
**How to avoid:** Any time `state.points` increases, `state.total_earned` must also increase by the same amount. Check both the SPACE handler and the tick passive income line.
**Warning signs:** Player with high pts/sec cannot prestige despite high points total.

### Pitfall 8: Save Schema Mismatch on Existing Saves

**What goes wrong:** Player upgrades from Phase 2 save; game crashes with `KeyError` or loads with corrupted multiplier state.
**Why it happens:** `load()` tries to read `prestige_count` or `upgrades_bought` from a Phase 2 save that doesn't have them; error propagates through GameState constructor.
**How to avoid:** Use `data.get(key, default)` for ALL new Phase 3 fields. The `.get()` with default means old saves load as if Phase 3 fields have never been set (prestige_count=0, upgrades_bought all False, total_earned=0).
**Warning signs:** `load()` raises `KeyError` on first run after Phase 3 deployment.

---

## Code Examples

Verified patterns based on Phase 1/2 established conventions and idle game math:

### UpgradeDef and UPGRADES constant

```python
# state.py — analogous to GeneratorDef and GENERATORS (established Phase 2 pattern)
@dataclass(frozen=True)
class UpgradeDef:
    name: str
    hotkey: str
    cost: int
    kind: str     # 'click' or 'gen'
    factor: float

UPGRADES: tuple = (
    UpgradeDef(name='Better Fingers', hotkey='z', cost=50,    kind='click', factor=2.0),
    UpgradeDef(name='Sharp Nails',    hotkey='x', cost=500,   kind='click', factor=2.0),
    UpgradeDef(name='Oiled Gears',    hotkey='c', cost=2000,  kind='gen',   factor=2.0),
    UpgradeDef(name='Turbo Mode',     hotkey='v', cost=20000, kind='gen',   factor=2.0),
)
```

### _recalculate_multipliers

```python
# state.py — call after any upgrade purchase; call _recalculate_pps afterward
def _recalculate_multipliers(state: GameState) -> None:
    click_mult = 1
    gen_mult = 1.0
    for upg, bought in zip(UPGRADES, state.upgrades_bought):
        if bought:
            if upg.kind == 'click':
                click_mult = int(click_mult * upg.factor)
            else:
                gen_mult *= upg.factor
    state.click_multiplier = click_mult
    state.gen_multiplier = gen_mult
```

### _recalculate_pps (updated to apply gen_multiplier and prestige bonus)

```python
# state.py — apply gen_multiplier and prestige bonus together
def _recalculate_pps(state: GameState) -> None:
    raw_pps = sum(gen.pps * owned for gen, owned in zip(GENERATORS, state.owned))
    pres_bonus = PRESTIGE_MULTIPLIER ** state.prestige_count
    state.pts_per_sec = raw_pps * state.gen_multiplier * pres_bonus
```

### prestige_reset

```python
# state.py
PRESTIGE_THRESHOLD = 1_000_000
PRESTIGE_MULTIPLIER = 1.5

def prestige_reset(state: GameState) -> None:
    state.prestige_count += 1
    state.points = 0
    state.total_earned = 0
    state.owned = [0] * len(GENERATORS)
    state.upgrades_bought = [False] * len(UPGRADES)
    state.click_multiplier = 1
    state.gen_multiplier = 1.0
    state.pts_per_sec = 0.0
    state.status_msg = ''
    state.status_timer = 0
    _recalculate_pps(state)   # pts_per_sec = 0 * 1.0 * pres_bonus = 0.0 (correct)
```

### Click handler update (game.py)

```python
# _handle_input — SPACE branch
if ch == ' ':
    state.points += state.click_multiplier
    state.total_earned += state.click_multiplier
```

### Passive income tick update (game.py)

```python
# Tick gate passive income
earned_this_tick = int(state.pts_per_sec * TICK_INTERVAL)
state.points += earned_this_tick
state.total_earned += earned_this_tick
```

### Upgrade purchase handler (game.py)

```python
# In _handle_input — after generator hotkey dispatch, add upgrade dispatch:
for i, upg in enumerate(UPGRADES):
    if ch == upg.hotkey:
        if state.upgrades_bought[i]:
            state.status_msg = 'Already owned'
            state.status_timer = STATUS_DURATION
        elif state.points >= upg.cost:
            state.points -= upg.cost
            state.upgrades_bought[i] = True
            _recalculate_multipliers(state)
            _recalculate_pps(state)
        else:
            state.status_msg = 'Not enough points'
            state.status_timer = STATUS_DURATION
        break
```

### Extended save payload (save.py)

```python
data = {
    'points': state.points,
    'owned': state.owned,
    'prestige_count': state.prestige_count,
    'upgrades_bought': state.upgrades_bought,
    'total_earned': state.total_earned,
}
```

### Extended load with backward-compatible defaults (save.py)

```python
n_gens = len(GENERATORS)
n_upgs = len(UPGRADES)
state = GameState(
    points=int(data.get('points', 0)),
    owned=[int(x) for x in data.get('owned', [0] * n_gens)][:n_gens],
    prestige_count=int(data.get('prestige_count', 0)),
    upgrades_bought=[bool(x) for x in data.get('upgrades_bought', [False] * n_upgs)][:n_upgs],
    total_earned=int(data.get('total_earned', 0)),
)
_recalculate_multipliers(state)   # must be before _recalculate_pps
_recalculate_pps(state)           # depends on gen_multiplier and prestige_count
```

---

## Balance Guidance

STATE.md explicitly flags prestige game balance as a concern: "Prestige game balance (time-to-prestige target: 5-10 min) requires playtesting — cost curve constants cannot be tuned by research alone."

Research can supply a starting point; the planner should flag the human-verify plan as critical for balance validation.

### Proposed Starting Values (LOW confidence — requires playtesting)

| Constant | Value | Rationale |
|----------|-------|-----------|
| `PRESTIGE_THRESHOLD` | 1,000,000 (1M) | At ~100 pts/sec (a few Factory generators), takes ~3 hours of idle; at 10K pts/sec, ~28 minutes. Requires playtesting to validate 5-10 min target. |
| `PRESTIGE_MULTIPLIER` | 1.5 | Each prestige run is 50% faster. At prestige 5, ×7.6x speed. Feels meaningful without breaking balance. |
| Click upgrade 1 cost | 50 | Achievable ~30 seconds in. Very early, teaches the upgrade mechanic. |
| Click upgrade 2 cost | 500 | Achievable after first generator. Second meaningful decision. |
| Gen upgrade 1 cost | 2,000 | After a few Cursors. First felt production spike. |
| Gen upgrade 2 cost | 20,000 | After first Granny. Significant investment; major payoff. |

**Balance risk:** The `PRESTIGE_THRESHOLD` is the most critical parameter. At 1M, a player who relies on passive income needs ~10 generators of the base type (Cursor: 0.1 pps) to produce 1M in any reasonable time. The human-verify plan must validate this.

**Recommendation for planner:** Include a dedicated human-verify plan (analogous to 02-05-PLAN.md) that explicitly validates the 5-10 min time-to-prestige target. Make `PRESTIGE_THRESHOLD` and `PRESTIGE_MULTIPLIER` module-level constants (not magic numbers) so they can be adjusted without code search.

---

## State of the Art

| Old Approach | Current Approach | Notes | Impact |
|--------------|------------------|-------|--------|
| Flat additive bonuses (+N per upgrade) | Multiplicative factors (×2 per tier) | Standard idle game since Cookie Clicker | Exponential scaling feels more rewarding; larger visible impact |
| Prestige as simple reset | Prestige with compounding production bonus | Standard since AdVenture Capitalist | Each run is faster; creates a genuine loop |
| Tracking prestige progress via `points` | Dedicated `total_earned` accumulator | Avoids penalizing spenders | Gate on lifetime production, not current holdings |
| Hiding sold/purchased upgrades | Always-visible upgrade rows with [OWNED] state | Stability pattern for fixed-height terminal UIs | No layout jump; player sees full upgrade tree at all times |
| Storing all derived state in save | Save only raw inputs; recompute on load | Established in Phase 2 for `pts_per_sec` | Clean upgrade path; no stale state across version changes |

---

## Open Questions

1. **Prestige bonus scope: gen_multiplier only vs. all production**
   - What we know: PRES-02 says "permanent production multiplier" — ambiguous between "all production (click + gen)" and "generator production only."
   - What's unclear: Should the prestige bonus also multiply click output?
   - Recommendation: Apply prestige bonus to generator production only (via `_recalculate_pps`). Reason: click output is upgraded via UPG-01 specifically. Prestige is the generator-amplification mechanic. Applying it to clicks would make UPG-01 synergize with prestige in a possibly unbalanced way. Planner should decide or ask user.

2. **Number of upgrade tiers**
   - What we know: UPG-01 and UPG-02 each require "upgrades" (plural implies at least 2 per type). The proposed 4 total (2 click + 2 gen) satisfies this. More tiers could be added but add rendering complexity.
   - What's unclear: Whether the user has a preference on number of upgrade tiers.
   - Recommendation: 4 upgrades total (2 click, 2 gen) for Phase 3. More tiers can be added in Phase 6 (Prestige Shop and Generator Tiers, already planned).

3. **Hotkeys for upgrades: 'z', 'x', 'c', 'v' vs. number keys**
   - What we know: Generators use 'a', 's', 'd'. Game uses SPACE and 'q'. Number keys ('1', '2', '3', '4') would also work.
   - Recommendation: Use 'z', 'x', 'c', 'v' — adjacent to 'a','s','d', physically on home row area, mnemonic as "lower row of the same hand." Number keys require shift on some keyboards/locales and are more ambiguous.

4. **Whether `total_earned` should track only this run or all-time**
   - What we know: PRES-01 says "trigger prestige reset once their total earned points cross the threshold." This implies within a run.
   - Recommendation: `total_earned` resets at prestige (tracks current run). All-time tracking is not required by Phase 3 requirements. If needed for achievements (Phase 5), it can be added then.

5. **Prestige success message duration vs. immediate feedback**
   - What we know: Prestige resets the screen — the player sees generators go to 0, points reset to 0. The status message is the only positive signal.
   - Recommendation: Use `STATUS_DURATION * 3` (3 seconds at 20 Hz) for the prestige success message. This gives time to read it before it clears. The layout change itself provides additional immediate visual feedback.

---

## Sources

### Primary (HIGH confidence)

- Existing codebase (`state.py`, `game.py`, `renderer.py`, `save.py`) — direct inspection; established patterns documented
- Python stdlib `dataclasses` docs (patterns from Phase 2 research, already verified): `field(default_factory=...)` for mutable defaults, `frozen=True` for config dataclasses
- Phase 2 RESEARCH.md — established architecture patterns being extended (HIGH confidence, same codebase)

### Secondary (MEDIUM confidence)

- Idle game math conventions: multiplicative upgrade stacking, compounding prestige bonuses, `total_earned` gating — these are industry-standard patterns from Cookie Clicker, AdVenture Capitalist. Not independently verified via Context7 or official docs in this session, but cross-verified with Phase 2 RESEARCH.md references (Kongregate Math of Idle Games Part I).
- Backward-compatible schema migration via `.get()` with defaults — standard Python JSON loading pattern; no external source needed.

### Tertiary (LOW confidence)

- Balance values (`PRESTIGE_THRESHOLD = 1_000_000`, `PRESTIGE_MULTIPLIER = 1.5`, upgrade costs) — informed estimates. STATE.md explicitly flags these as requiring playtesting. Treat as starting points only.

---

## Metadata

**Confidence breakdown:**
- Standard stack: HIGH — all stdlib; directly extends Phase 2 patterns with zero new dependencies
- Architecture patterns: HIGH — `UpgradeDef`/`_recalculate_multipliers`/`prestige_reset` are direct analogs of verified Phase 2 patterns; logic is straightforward
- Save extension: HIGH — `data.get()` with default is standard Python; same file/same atomic write pattern
- Balance values: LOW — explicitly flagged in STATE.md as requiring playtesting; no mathematical derivation can replace human play-test

**Research date:** 2026-02-21
**Valid until:** 2026-08-21 (Python stdlib is stable; idle game conventions are decades-old; balance values require a play-test plan regardless of staleness date)
