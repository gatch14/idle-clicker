# Phase 6: Prestige Shop and Generator Tiers - Research

**Researched:** 2026-02-21
**Domain:** Idle clicker game progression — prestige economy, persistent upgrades, generator expansion
**Confidence:** HIGH (codebase direct inspection) / MEDIUM (idle game design patterns from verified sources)

---

## Summary

Phase 6 is the final phase of the roadmap and its goal is currently undefined ("To be planned"). Based on the name "Prestige Shop and Generator Tiers" and the state of the codebase, this phase should deliver two interlocking features: (1) a prestige currency system that gives prestige resets tangible, spendable rewards beyond a passive multiplier, and (2) more generator types that extend the mid-to-late game content. These features transform the prestige loop from a one-time mechanical bonus into a long-term progression economy.

The existing prestige system (Phase 3) awards a 1.5x production multiplier per reset — this is already working and tested. What's missing is a spendable prestige currency that persists across resets and a prestige shop where players spend it on permanent unlockable upgrades. Generator tiers (more generator types) give players more things to spend regular points on and create natural progression milestones. Both features extend the session length and increase the reason-to-prestige loop.

The codebase is clean and well-structured. All state lives in `state.py` (dataclasses), logic is in `game.py`, rendering in `renderer.py`, and persistence in `save.py`. The established pattern for new features is: define frozen dataclasses in `state.py`, add fields to `GameState`, add hotkey dispatch in `game.py/_handle_input`, add renderer rows in `renderer.py/_build_frame`, and extend `save.py` with backward-compat `.get()` loading. Phase 6 should follow this exact pattern.

**Primary recommendation:** Implement a prestige points (PP) economy where each prestige awards PP based on prestige_count, and a prestige shop (hotkey 'b' = buy/shop) offers 3–5 permanent upgrades purchasable with PP. Add 2–3 new generator types (tiers 4–6) to extend the content ladder. Keep everything within the stdlib-only, terminal-only, ANSI constraints that define this project.

---

## Phase Goal (Proposed)

**Defined here because ROADMAP.md marks it as "To be planned".**

> **Goal:** Players earn Prestige Points (PP) with each prestige reset and spend them in a persistent Prestige Shop on permanent upgrades that survive future resets. Additional generator tiers extend the content ladder and give players meaningful targets to reach before prestiging.

**Success criteria (proposed):**
1. Each prestige reset awards PP visible in the UI (amount shown before and after reset)
2. A Prestige Shop section lists permanent upgrades purchasable with PP
3. At least 3 prestige shop upgrades are available (e.g. click bonus, pps bonus, prestige threshold reduction)
4. At least 2 new generator types exist beyond the current 3 (Tier 4 and Tier 5)
5. All prestige shop upgrades and PP balance persist across save/load cycles
6. PP are NOT reset on prestige (they are the permanent currency)
7. New generators and prestige shop rows do not cause layout regressions

---

## Codebase State (What Exists — HIGH confidence)

Inspected directly. All files read 2026-02-21.

### Existing Generators (`state.py`)

```python
GENERATORS: tuple = (
    GeneratorDef(name='Cursor',  hotkey='a', base_cost=10,   pps=0.1),
    GeneratorDef(name='Granny',  hotkey='s', base_cost=100,  pps=0.5),
    GeneratorDef(name='Factory', hotkey='d', base_cost=1100, pps=4.0),
)
GROWTH_RATE = 1.15
```

### Existing Upgrades (`state.py`)

```python
UPGRADES: tuple = (
    UpgradeDef(name='Better Fingers', hotkey='z', cost=50,    kind='click', factor=2.0),
    UpgradeDef(name='Sharp Nails',    hotkey='x', cost=500,   kind='click', factor=2.0),
    UpgradeDef(name='Oiled Gears',    hotkey='c', cost=2000,  kind='gen',   factor=2.0),
    UpgradeDef(name='Turbo Mode',     hotkey='v', cost=20000, kind='gen',   factor=2.0),
)
```

### Existing Prestige System (`state.py`)

- `PRESTIGE_THRESHOLD = 1_000_000` — total earned in one run to trigger prestige
- `PRESTIGE_MULTIPLIER = 1.5` — multiplier stacked per prestige
- `prestige_reset(state)` — increments `prestige_count`, zeros points/owned/upgrades/total_earned
- `_recalculate_pps` — applies `PRESTIGE_MULTIPLIER ** prestige_count` as pps bonus
- No prestige currency. No prestige shop. No PP field in GameState.

### Existing GameState fields (`state.py`)

```python
@dataclass
class GameState:
    points: int = 0
    pts_per_sec: float = 0.0
    running: bool = True
    owned: list              # [0, 0, 0] — one per generator
    status_msg: str = ''
    status_timer: int = 0
    upgrades_bought: list    # [False]*4 — one per upgrade
    click_multiplier: int = 1
    gen_multiplier: float = 1.0
    prestige_count: int = 0
    total_earned: int = 0
    achievements_unlocked: list  # [False]*7 — one per achievement
```

### Hotkeys Currently Allocated

| Key | Action |
|-----|--------|
| SPACE | Click (earn points) |
| Q | Quit |
| P | Prestige reset |
| A | Buy Cursor generator |
| S | Buy Granny generator |
| D | Buy Factory generator |
| Z | Buy Better Fingers upgrade |
| X | Buy Sharp Nails upgrade |
| C | Buy Oiled Gears upgrade |
| V | Buy Turbo Mode upgrade |

**Available hotkeys (lowercase letters not yet used):** e, f, g, h, i, j, k, l, m, n, o, r, t, u, w, y, b

### Save Schema (current)

```json
{
  "points": int,
  "owned": [int, int, int],
  "prestige_count": int,
  "upgrades_bought": [bool, bool, bool, bool],
  "total_earned": int,
  "achievements_unlocked": [bool * 7]
}
```

---

## Standard Stack

This is a stdlib-only Python project. There are no third-party libraries. The "stack" is the project's own module pattern.

### Core Module Pattern

| Module | Role | Pattern |
|--------|------|---------|
| `state.py` | All data definitions (frozen dataclasses) and pure state mutation functions | Define before `GameState` anything that `GameState.default_factory` references |
| `game.py` | Game loop, input dispatch, tick logic | `_handle_input` dispatches hotkeys; `_game_loop` runs ticks |
| `renderer.py` | ANSI terminal rendering | `_build_frame` builds complete frame string; no state mutation |
| `save.py` | JSON persistence | `save()` writes subset of state; `load()` uses `.get()` for backward compat |
| `tests/` | stdlib `unittest` | TDD: define tests first for new dataclasses and pure functions |
| `utils.py` | `format_number` only | K/M/B/T formatting |

**Installation:** None. `python game.py` only.

---

## Architecture Patterns

### Pattern 1: Frozen Dataclass for New Config Type

Every new game-object type is a frozen dataclass defined before `GameState`.

```python
# Source: state.py (existing pattern — GeneratorDef, UpgradeDef, AchievementDef all follow this)
@dataclass(frozen=True)
class PrestigeUpgradeDef:
    id: str
    name: str
    hotkey: str
    cost: int           # cost in Prestige Points (PP)
    description: str
    kind: str           # 'click_bonus' | 'gen_bonus' | 'threshold_reduce' etc.
    factor: float
```

**When to use:** Any new game object with static definition (not per-instance data).

### Pattern 2: List-of-booleans for Purchased State

All "bought" state tracks as a parallel list of booleans in `GameState`, indexed to match the definition tuple. Follows the existing `upgrades_bought` and `achievements_unlocked` pattern.

```python
# Source: state.py (existing pattern)
prestige_shop_bought: list = field(default_factory=lambda: [False] * len(PRESTIGE_SHOP))
```

### Pattern 3: Recalculate Functions for Derived State

Any multiplier that can be derived from persistent state must be recalculated via a `_recalculate_*` function called after load and after purchase. Never store derived values persistently.

```python
# Source: state.py — _recalculate_multipliers and _recalculate_pps follow this
def _recalculate_prestige_shop_effects(state: GameState) -> None:
    """Apply prestige shop upgrades to click_multiplier and gen_multiplier."""
    ...
```

**Critical ordering:** `_recalculate_prestige_shop_effects` must run before `_recalculate_pps` in `load()`, just as `_recalculate_multipliers` runs before `_recalculate_pps` today.

### Pattern 4: Backward-Compatible Load

New `GameState` fields added in Phase 6 must use `.get()` with safe defaults in `load()`.

```python
# Source: save.py (existing pattern for achievements_unlocked)
n_pshop = len(PRESTIGE_SHOP)
raw_pshop = [bool(x) for x in data.get('prestige_shop_bought', [])]
prestige_shop_bought = (raw_pshop + [False] * n_pshop)[:n_pshop]
```

### Pattern 5: Renderer Section with Stable Height

New UI sections use consistent row counts to avoid frame height instability.

```python
# Source: renderer.py _build_frame (existing pattern — upgrade rows always shown, [OWNED] when bought)
# New prestige shop section follows same approach: always show all shop rows
```

### Recommended File Structure Change

No new files needed. All additions go in existing modules:

```
state.py      ← PrestigeUpgradeDef, PRESTIGE_SHOP, PP award function,
                 prestige_shop_bought field in GameState, _recalculate_prestige_shop_effects
game.py       ← PP awarded on prestige_reset call, shop hotkey dispatch in _handle_input
renderer.py   ← PP balance row in stats, Prestige Shop section in _build_frame
save.py       ← pp_balance and prestige_shop_bought in save/load
tests/        ← test_prestige_shop.py (TDD)
```

### Recommended New Generators (Tier 4–5)

Add 2 new generators to extend the content ladder. Available hotkeys: `e`, `f`.

| Name | Hotkey | Base Cost | PPS | Notes |
|------|--------|-----------|-----|-------|
| Mine | e | 12,000 | 47.0 | ~10x Factory pps, ~11x cost |
| Laboratory | f | 130,000 | 260.0 | ~5.5x Mine pps, ~11x cost |

**Rationale:** Cookie Clicker-style cost scaling follows ~10–15x per tier; pps follows ~5–6x per tier. Factory (cost 1100, pps 4.0) → Mine (cost ~12K, pps ~47) → Lab (cost ~130K, pps ~260) maintains the existing 1.15 GROWTH_RATE curve and gives players a natural prestige target (need ~1M to prestige; need ~130K for Lab; prestige to afford Lab faster).

**Hotkeys:** `owned` list will grow from `[0,0,0]` to `[0,0,0,0,0]`. `GameState.owned` default_factory must update. Save backward-compat must handle shorter saved lists (existing `[:n]` slice pattern already handles this).

### Recommended Prestige Shop Upgrades

3 upgrades gives meaningful choice without over-complicating the UI:

| ID | Name | Hotkey | PP Cost | Effect |
|----|------|--------|---------|--------|
| pp_click_1 | Iron Will | 1 | 1 PP | click_multiplier ×2 (permanent) |
| pp_gen_1 | Streamlined | 2 | 2 PP | gen_multiplier ×1.5 (permanent, stacks with run upgrades) |
| pp_threshold | Experienced | 3 | 3 PP | PRESTIGE_THRESHOLD ×0.75 (need 25% fewer points to prestige) |

**PP award formula:** `prestige_count` (simple — each prestige awards 1 PP). This keeps the math simple and avoids the complex formulas used by commercial titles. Players earn 1 PP on their 1st prestige, another on 2nd, etc. After 3 prestiges they can unlock all 3 shop items. This is intentionally gentle for a terminal game.

**Alternative considered:** Award PP based on `total_earned` at prestige time (e.g., `floor(sqrt(total_earned / PRESTIGE_THRESHOLD))`). Rejected for Phase 6 — too complex to balance and explain in a terminal UI. Could be added as a future enhancement.

### Anti-Patterns to Avoid

- **Storing derived PP effects as separate multiplier fields:** The PP shop effects should be folded into the existing `click_multiplier` and `gen_multiplier` via `_recalculate_prestige_shop_effects`, not stored separately. Avoids double-application.
- **Resetting PP on prestige:** PP is the permanent prestige currency — it must NOT be zeroed in `prestige_reset()`. Only `points`, `total_earned`, `owned`, `upgrades_bought`, `click_multiplier`, `gen_multiplier`, `pts_per_sec`, `status_msg`, `status_timer` get reset.
- **Hardcoding owned list length as 3:** `GameState.owned` default_factory must reference `len(GENERATORS)`. This is already the case for `upgrades_bought` and `achievements_unlocked`. The existing `GameState.owned` is hardcoded as `[0, 0, 0]` — this MUST be fixed to `[0] * len(GENERATORS)` when generators expand.
- **Adding hotkeys that conflict:** All new hotkeys must be verified against the allocated hotkeys table above. `e` and `f` for new generators, `1`, `2`, `3` for prestige shop (numeral keys not yet used — clean).

---

## Don't Hand-Roll

| Problem | Don't Build | Use Instead | Why |
|---------|-------------|-------------|-----|
| Number formatting | Custom formatter | `utils.format_number()` | Already handles K/M/B/T; use consistently for PP display |
| Atomic save | Custom file write | `save.py` mkstemp + os.replace() pattern | Already correct for Windows + POSIX |
| Derived-state recalculation | Inline computation in game loop | `_recalculate_*` functions in state.py | Ensures consistency on load and on purchase |
| Backward compat loading | Version numbers / migration scripts | `.get()` + slice padding pattern | Already battle-tested in phases 3 and 5 |
| Test framework | pytest or custom runner | `unittest.TestCase` (stdlib) | Project constraint; already used in all test files |

**Key insight:** This codebase has solved all its infrastructure problems well. Phase 6 should reuse every existing pattern rather than inventing new ones. The risk is over-engineering — keep it simple.

---

## Common Pitfalls

### Pitfall 1: Hardcoded `owned = [0, 0, 0]`

**What goes wrong:** Adding generator 4 and 5 while `GameState.owned` defaults to `[0, 0, 0]` causes `zip(GENERATORS, state.owned)` to silently drop new generators (zip stops at shortest).
**Why it happens:** The original code set owned as a literal list of 3 zeros, not `[0] * len(GENERATORS)`.
**How to avoid:** First task of Phase 6 plan must update `GameState.owned` default_factory to `lambda: [0] * len(GENERATORS)`. Test: `len(GameState().owned) == len(GENERATORS)`.
**Warning signs:** New generators produce 0 pps despite being owned. Save/load drops new generators silently.

### Pitfall 2: PP Zeroed on Prestige

**What goes wrong:** If `prestige_reset()` in `state.py` zeros `pp_balance`, players lose their prestige currency permanently.
**Why it happens:** `prestige_reset` currently resets all run-state. PP is permanent meta-currency and must be excluded.
**How to avoid:** Do NOT include `pp_balance` or `prestige_shop_bought` in the `prestige_reset()` zero-out block. TDD test: after prestige_reset, `pp_balance` retains its value.
**Warning signs:** PP shows 0 after every prestige.

### Pitfall 3: Double-Application of PP Shop Effects

**What goes wrong:** If `_recalculate_prestige_shop_effects` AND the game loop both apply shop bonuses, click_multiplier and gen_multiplier are doubled.
**Why it happens:** Prestige bonus is already applied only in `_recalculate_pps` (not in `_recalculate_multipliers`). PP shop effects must follow the same discipline: apply in exactly one place.
**How to avoid:** `_recalculate_prestige_shop_effects` sets a `pp_click_bonus` and `pp_gen_bonus` field, OR it applies bonuses directly inside the existing `_recalculate_multipliers` by iterating over shop upgrades too. The cleanest approach: extend `_recalculate_multipliers` to include prestige shop 'click' and 'gen' kinds, so there is one recalculation function per multiplier type.
**Warning signs:** click_multiplier or pts_per_sec looks 2x what math predicts.

### Pitfall 4: Frame Height Instability from New Sections

**What goes wrong:** Adding a prestige shop section increases frame height. If the terminal is short, content overflows or gets cut. The existing layout already has ~18 rows of content.
**Why it happens:** `_build_frame` calculates `top_pad` based on `content_height`. Adding rows shifts content down, potentially below terminal bottom.
**How to avoid:** Count current rows (17–18 lines) before adding new ones. Keep prestige shop compact: a header + N rows (3 rows for 3 upgrades). Test in a 24-row terminal — standard default. Use the existing `top_pad = max(0, ...)` mechanism; it handles overflow gracefully (just loses centering).
**Warning signs:** Footer scrolls off screen; terminal wraps content.

### Pitfall 5: PP Balance Not Saved

**What goes wrong:** `pp_balance` and `prestige_shop_bought` not added to `save()` data dict, so they reset to 0 on every launch.
**Why it happens:** Easy to forget when extending the save schema — save.py must be updated alongside state.py.
**How to avoid:** The save plan must explicitly list `pp_balance` and `prestige_shop_bought` as fields to add to the `data` dict in `save()`. Backward-compat load with `.get()` defaults. TDD: save then load, verify PP balance and shop bought state survive.
**Warning signs:** PP balance shows 0 on every game launch despite having earned PP.

### Pitfall 6: PP Award Timing vs prestige_reset

**What goes wrong:** PP is awarded inside `prestige_reset()` in `state.py`, but the function also zeros `total_earned`. If PP award is calculated from `total_earned`, it must be calculated BEFORE zeroing.
**Why it happens:** `prestige_reset` zeros `total_earned`. If PP formula uses `total_earned`, the calc must happen before zeroing.
**How to avoid:** Award PP in `game.py/_handle_input` BEFORE calling `prestige_reset(state)`, or calculate PP inside `prestige_reset` before zeroing. Simplest: calculate and award in `prestige_reset` at the top, before zeroing fields. If using fixed `+1 PP per prestige`, no dependency on total_earned — no timing issue.
**Warning signs:** PP is always 0 after prestige despite the award logic existing.

---

## Code Examples

Patterns to follow, directly from the existing codebase:

### New Dataclass Pattern (follow AchievementDef)

```python
# Source: state.py — AchievementDef
@dataclass(frozen=True)
class PrestigeUpgradeDef:
    id: str
    name: str
    hotkey: str
    cost: int       # in Prestige Points
    description: str
    kind: str       # 'click' | 'gen' | 'threshold'
    factor: float

PRESTIGE_SHOP: tuple = (
    PrestigeUpgradeDef('pp_click_1',  'Iron Will',   '1', cost=1, description='+100% click (permanent)', kind='click', factor=2.0),
    PrestigeUpgradeDef('pp_gen_1',    'Streamlined', '2', cost=2, description='+50% gen (permanent)',   kind='gen',   factor=1.5),
    PrestigeUpgradeDef('pp_threshold','Experienced', '3', cost=3, description='-25% prestige threshold', kind='threshold', factor=0.75),
)
```

### GameState Extension Pattern (follow Phase 5 achievements)

```python
# Source: state.py — achievements_unlocked Phase 5 addition
# Phase 6 additions to GameState:
pp_balance: int = 0
prestige_shop_bought: list = field(default_factory=lambda: [False] * len(PRESTIGE_SHOP))
```

### Hotkey Dispatch Pattern (follow upgrade dispatch in game.py)

```python
# Source: game.py — _handle_input, upgrade hotkey dispatch
for i, pshop in enumerate(PRESTIGE_SHOP):
    if ch == pshop.hotkey:
        if state.prestige_shop_bought[i]:
            state.status_msg = 'Already owned'
            state.status_timer = STATUS_DURATION
        elif state.pp_balance >= pshop.cost:
            state.pp_balance -= pshop.cost
            state.prestige_shop_bought[i] = True
            _recalculate_multipliers(state)   # PP shop 'click'/'gen' effects
            _recalculate_pps(state)
        else:
            state.status_msg = f'Need {pshop.cost} PP'
            state.status_timer = STATUS_DURATION
        break
```

### prestige_reset PP Award (in state.py)

```python
# Source: state.py — prestige_reset (existing function to modify)
def prestige_reset(state: GameState) -> None:
    # Award PP BEFORE zeroing (if formula uses total_earned)
    state.pp_balance += 1       # simple: +1 PP per prestige
    state.prestige_count += 1
    # Zero run-state (pp_balance and prestige_shop_bought NOT zeroed)
    state.points = 0
    state.total_earned = 0
    state.owned = [0] * len(GENERATORS)
    state.upgrades_bought = [False] * len(UPGRADES)
    state.click_multiplier = 1
    state.gen_multiplier = 1.0
    state.pts_per_sec = 0.0
    state.status_msg = ''
    state.status_timer = 0
    _recalculate_pps(state)
    # NOTE: _recalculate_multipliers must be called after load() for PP shop effects
    # but NOT called here (shop effects apply via recalculate_multipliers which reads
    # prestige_shop_bought, which is not reset)
```

### Save Extension Pattern (follow Phase 5)

```python
# Source: save.py — save() and load()
# In save():
data = {
    ...existing fields...,
    'pp_balance': state.pp_balance,
    'prestige_shop_bought': state.prestige_shop_bought,
}

# In load():
n_pshop = len(PRESTIGE_SHOP)
raw_pshop = [bool(x) for x in data.get('prestige_shop_bought', [])]
prestige_shop_bought = (raw_pshop + [False] * n_pshop)[:n_pshop]
state = GameState(
    ...existing fields...,
    pp_balance=int(data.get('pp_balance', 0)),
    prestige_shop_bought=prestige_shop_bought,
)
```

### Renderer PP Stats Row and Shop Section

```python
# Source: renderer.py — _build_frame (existing pattern for stats lines)
# PP balance row (always visible, even at 0):
line_pp = f'Prestige Points: {state.pp_balance}'.center(cols)

# Prestige Shop section (after upgrades, before prestige trigger row):
pshop_header = 'Prestige Shop (spend PP):'.center(cols)
pshop_rows = []
for i, pshop in enumerate(PRESTIGE_SHOP):
    bought = state.prestige_shop_bought[i]
    if bought:
        row = DIM + f'  [{pshop.hotkey}] {pshop.name:<14}  [OWNED]' + RESET
    else:
        affordable = state.pp_balance >= pshop.cost
        style = BOLD if affordable else DIM
        row = style + f'  [{pshop.hotkey}] {pshop.name:<14}  Cost:{pshop.cost}PP  {pshop.description}' + RESET
    pshop_rows.append(row)
```

---

## Proposed Plans for Phase 6

Based on the research, Phase 6 should break into these plans:

| Plan | Title | Scope |
|------|-------|-------|
| 06-01 | State layer — PrestigeUpgradeDef, PRESTIGE_SHOP, PP fields, new generators via TDD | state.py + tests/test_prestige_shop.py |
| 06-02 | Save/load — extend schema for pp_balance + prestige_shop_bought + new generator count | save.py |
| 06-03 | Game loop — PP award on prestige, prestige shop hotkey dispatch, fix owned default | game.py |
| 06-04 | Renderer — PP balance row, new generator rows, prestige shop section | renderer.py |
| 06-05 | Human verification — full end-to-end prestige shop + generator tiers play-test | Human checkpoint |

---

## State of the Art

This is an internal project, not following an external framework that evolves. The "state of the art" here is the pattern decisions made across phases.

| Phase | Pattern Established | Phase 6 Must Follow |
|-------|--------------------|--------------------|
| Phase 2 | `GeneratorDef` frozen dataclass, `GROWTH_RATE`, `generator_cost()` | Add new generators to GENERATORS tuple; `generator_cost` works automatically |
| Phase 3 | `UpgradeDef`, `_recalculate_multipliers`, `prestige_reset()` | PP shop effects fold into `_recalculate_multipliers` |
| Phase 5 | `default_factory=lambda: [False] * len(COLLECTION)` for parallel bool lists | `prestige_shop_bought` uses same pattern |
| Phase 5 | `(raw + [False]*n)[:n]` backward-compat load padding | `prestige_shop_bought` load uses same |
| Phase 3 | `_recalculate_multipliers` must precede `_recalculate_pps` in `load()` | PP shop recalculation must also precede `_recalculate_pps` |

---

## Open Questions

1. **PP formula: flat (+1 per prestige) vs. earnings-based**
   - What we know: flat is simple and predictable; earnings-based rewards faster runs
   - What's unclear: which feels more satisfying in this context; how to display the formula clearly in the terminal
   - Recommendation: use flat `+1 PP per prestige` for Phase 6. Simple to understand, simple to display ("Prestige! +1 PP awarded"). Earnings-based is a future enhancement.

2. **How many prestige shop upgrades: 3 vs. 5**
   - What we know: 3 upgrades = 3 rows; 5 = 5 rows. Current UI has ~18 content rows in a 24-row terminal; 5 shop rows would push to ~23 rows, leaving almost no centering pad.
   - What's unclear: exact terminal height tolerance
   - Recommendation: 3 upgrades. Safe for 24-row terminals, already allows all shop items in one prestige run.

3. **How many new generators: 2 vs. 3**
   - What we know: 2 new generators = 2 more hotkeys (e, f); 3 = e, f, g
   - What's unclear: whether a 6th generator is needed for late-game depth
   - Recommendation: 2 new generators (Mine + Laboratory) for Phase 6. A 6th could be a follow-up.

4. **Prestige threshold for Phase 6 runs: should 'Experienced' shop upgrade reduce threshold?**
   - What we know: `PRESTIGE_THRESHOLD = 1_000_000` is a constant. A shop upgrade reducing it to 750K would need dynamic threshold in game.py.
   - What's unclear: whether dynamic threshold breaks any existing assertions or tests
   - Recommendation: implement a `effective_prestige_threshold(state)` function that returns `int(PRESTIGE_THRESHOLD * factor)` if Experienced is bought, otherwise `PRESTIGE_THRESHOLD`. Use this in `game.py/_handle_input` prestige check and in `renderer.py` prestige trigger row display.

5. **`GameState.owned` hardcoded `[0, 0, 0]`**
   - What we know: current default_factory is `lambda: [0, 0, 0]`, NOT `lambda: [0] * len(GENERATORS)`. This is a bug waiting to happen when GENERATORS grows.
   - What's unclear: whether existing tests hard-test the length as 3 (they do: `test_owned_defaults_to_three_zeros`)
   - Recommendation: First task in 06-01 plan — change default_factory to `lambda: [0] * len(GENERATORS)`. Update test to assert `len(GameState().owned) == len(GENERATORS)` instead of hardcoding 3.

---

## Sources

### Primary (HIGH confidence)

- Direct codebase inspection: `state.py`, `game.py`, `renderer.py`, `save.py`, `tests/` — read 2026-02-21
- `.planning/REQUIREMENTS.md` — requirements and traceability table
- `.planning/STATE.md` — accumulated decisions log
- `.planning/ROADMAP.md` — phase definitions

### Secondary (MEDIUM confidence)

- [The Math of Idle Games, Part III (Kongregate/GameDeveloper)](https://blog.kongregate.com/the-math-of-idle-games-part-iii/) — prestige currency formula categories (lifetime vs. run-based)
- [GameAnalytics: The Math Behind Idle Games](https://gameanalytics.com/blog/idle-game-mathematics/) — generator tier design, exponential cost/pps scaling ratios

### Tertiary (LOW confidence)

- [Cookie Clicker Wiki: Heavenly Chips](https://cookieclicker.fandom.com/wiki/Heavenly_Chips) — reference for complex prestige formula (rejected in favor of simple flat PP)
- [WebSearch: prestige points shop persist across resets] — design patterns confirmed by multiple sources

---

## Metadata

**Confidence breakdown:**
- Phase goal (proposed): MEDIUM — derived from phase name + codebase gaps, no CONTEXT.md yet
- Codebase state: HIGH — direct file inspection
- Generator additions: HIGH — follows established GeneratorDef pattern exactly
- Prestige shop design: MEDIUM — idle game design patterns from secondary sources + adaptation to this codebase
- PP balance math: MEDIUM — flat formula chosen for simplicity; commercial formulas are more complex
- Pitfalls: HIGH — derived from direct code inspection and established decision log

**Research date:** 2026-02-21
**Valid until:** 2026-03-21 (stable Python stdlib domain; game design choices are project-specific)
