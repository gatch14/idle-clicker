from dataclasses import dataclass, field
from typing import Callable


@dataclass(frozen=True)
class GeneratorDef:
    name: str
    hotkey: str
    base_cost: int
    pps: float


GROWTH_RATE = 1.15

# GENERATORS must be defined BEFORE GameState so len(GENERATORS) is available
# for the owned default_factory.
GENERATORS: tuple = (
    GeneratorDef(name='Cursor',     hotkey='a', base_cost=10,     pps=0.1),
    GeneratorDef(name='Granny',     hotkey='s', base_cost=100,    pps=0.5),
    GeneratorDef(name='Factory',    hotkey='d', base_cost=1100,   pps=4.0),
    GeneratorDef(name='Mine',       hotkey='e', base_cost=12000,  pps=47.0),
    GeneratorDef(name='Laboratory', hotkey='f', base_cost=130000, pps=260.0),
)


def generator_cost(gen: GeneratorDef, owned: int) -> int:
    """Return integer cost of the next unit of this generator type."""
    return int(gen.base_cost * (GROWTH_RATE ** owned))


@dataclass(frozen=True)
class UpgradeDef:
    name: str
    hotkey: str
    cost: int
    kind: str   # 'click' or 'gen'
    factor: float


# UPGRADES must be defined before GameState so len(UPGRADES) is available
# for the default_factory.
UPGRADES: tuple = (
    UpgradeDef(name='Better Fingers', hotkey='z', cost=50,    kind='click', factor=2.0),
    UpgradeDef(name='Sharp Nails',    hotkey='x', cost=500,   kind='click', factor=2.0),
    UpgradeDef(name='Oiled Gears',    hotkey='c', cost=2000,  kind='gen',   factor=2.0),
    UpgradeDef(name='Turbo Mode',     hotkey='v', cost=20000, kind='gen',   factor=2.0),
)

# Prestige constants
PRESTIGE_THRESHOLD: int = 1_000_000
PRESTIGE_MULTIPLIER: float = 1.5
PRESTIGE_HOTKEY: str = 'p'


# AchievementDef and ACHIEVEMENTS must be defined BEFORE GameState because
# GameState.achievements_unlocked default_factory uses len(ACHIEVEMENTS).
# Lambda predicate bodies reference GameState by name but are evaluated lazily —
# GameState exists by the time any predicate is called.
@dataclass(frozen=True)
class AchievementDef:
    id: str
    name: str
    description: str
    condition: Callable[['GameState'], bool] = field(compare=False, hash=False)


ACHIEVEMENTS: tuple = (
    AchievementDef('first_click',     'First Click',     'You clicked for the first time!',
                   lambda s: s.total_earned >= 1),
    AchievementDef('first_generator', 'First Generator', 'You bought your first generator.',
                   lambda s: sum(s.owned) >= 1),
    AchievementDef('ten_generators',  'Mass Production',  'You own 10 generators!',
                   lambda s: sum(s.owned) >= 10),
    AchievementDef('first_upgrade',   'Upgrade!',         'You bought your first upgrade.',
                   lambda s: any(s.upgrades_bought)),
    AchievementDef('first_prestige',  'Prestige!',        'You completed a prestige reset.',
                   lambda s: s.prestige_count >= 1),
    AchievementDef('earn_1k',         'Getting Started',  'Earn 1,000 total points.',
                   lambda s: s.total_earned >= 1_000),
    AchievementDef('earn_1m',         'Millionaire',      'Earn 1,000,000 total points.',
                   lambda s: s.total_earned >= 1_000_000),
)


# PrestigeUpgradeDef and PRESTIGE_SHOP must be defined BEFORE GameState because
# GameState.prestige_shop_bought default_factory uses len(PRESTIGE_SHOP).
@dataclass(frozen=True)
class PrestigeUpgradeDef:
    id: str
    name: str
    hotkey: str
    cost: int           # cost in Prestige Points (PP)
    description: str
    kind: str           # 'click' | 'gen' | 'threshold'
    factor: float


PRESTIGE_SHOP: tuple = (
    PrestigeUpgradeDef('pp_click_1',   'Iron Will',   '1', cost=1, description='+100% click (permanent)', kind='click',     factor=2.0),
    PrestigeUpgradeDef('pp_gen_1',     'Streamlined', '2', cost=2, description='+50% gen (permanent)',    kind='gen',       factor=1.5),
    PrestigeUpgradeDef('pp_threshold', 'Experienced', '3', cost=3, description='-25% prestige threshold', kind='threshold', factor=0.75),
)


@dataclass
class GameState:
    points: int = 0
    pts_per_sec: float = 0.0
    running: bool = True
    owned: list = field(default_factory=lambda: [0] * len(GENERATORS))
    status_msg: str = ''
    status_timer: int = 0
    # Phase 3 fields
    upgrades_bought: list = field(default_factory=lambda: [False] * len(UPGRADES))
    click_multiplier: int = 1
    gen_multiplier: float = 1.0
    prestige_count: int = 0
    total_earned: int = 0
    # Phase 5 fields
    achievements_unlocked: list = field(default_factory=lambda: [False] * len(ACHIEVEMENTS))
    # Phase 6 fields
    pp_balance: int = 0
    prestige_shop_bought: list = field(default_factory=lambda: [False] * len(PRESTIGE_SHOP))


def _recalculate_multipliers(state: GameState) -> None:
    """Recompute click_multiplier and gen_multiplier from upgrades_bought and prestige_shop_bought.

    Uses multiplicative stacking: each bought upgrade or shop item multiplies the
    running product by its factor. PRESTIGE_SHOP 'click' and 'gen' effects are
    folded here — single source of truth, no double-application.
    Call after any upgrade purchase or prestige shop purchase.
    """
    click_mult: float = 1.0
    gen_mult: float = 1.0
    for upg, bought in zip(UPGRADES, state.upgrades_bought):
        if bought:
            if upg.kind == 'click':
                click_mult *= upg.factor
            elif upg.kind == 'gen':
                gen_mult *= upg.factor
    # Fold prestige shop 'click' and 'gen' effects into the same multipliers
    for pshop, bought in zip(PRESTIGE_SHOP, state.prestige_shop_bought):
        if bought:
            if pshop.kind == 'click':
                click_mult *= pshop.factor
            elif pshop.kind == 'gen':
                gen_mult *= pshop.factor
    state.click_multiplier = int(click_mult)
    state.gen_multiplier = gen_mult


def _recalculate_pps(state: GameState) -> None:
    """Recompute pts_per_sec from owned counts, gen_multiplier, and prestige bonus.

    Formula: raw_pps * gen_multiplier * (PRESTIGE_MULTIPLIER ** prestige_count)
    Prestige bonus is applied here only — not in _recalculate_multipliers.
    Call after any generator purchase or prestige reset.
    """
    raw_pps = sum(
        gen.pps * owned
        for gen, owned in zip(GENERATORS, state.owned)
    )
    pres_bonus = PRESTIGE_MULTIPLIER ** state.prestige_count
    state.pts_per_sec = raw_pps * state.gen_multiplier * pres_bonus


def prestige_bonus(prestige_count: int) -> float:
    """Return the passive prestige multiplier for a given prestige_count.

    prestige_count=0 -> 1.0, count=1 -> 1.5, count=2 -> 2.25
    """
    return PRESTIGE_MULTIPLIER ** prestige_count


def prestige_reset(state: GameState) -> None:
    """Perform a prestige reset: award PP, increment prestige_count and zero run-state.

    pp_balance is incremented FIRST (before any zeroing) — PP is permanent meta-currency.
    pp_balance and prestige_shop_bought are NOT zeroed — they persist across resets.
    Calls _recalculate_pps internally so pts_per_sec is consistent on return.
    """
    # Award PP before zeroing run-state (permanent meta-currency)
    state.pp_balance += 1
    state.prestige_count += 1
    # Zero all run-state fields (pp_balance and prestige_shop_bought intentionally excluded)
    state.points = 0
    state.total_earned = 0
    state.owned = [0] * len(GENERATORS)
    state.upgrades_bought = [False] * len(UPGRADES)
    state.click_multiplier = 1
    state.gen_multiplier = 1.0
    state.pts_per_sec = 0.0
    state.status_msg = ''
    state.status_timer = 0
    # Recalculate pps — with all owned=0 this will be 0.0, but the call
    # ensures the prestige bonus is properly factored in if generators exist.
    _recalculate_pps(state)


def effective_prestige_threshold(state: GameState) -> int:
    """Return the effective prestige threshold considering 'Experienced' shop upgrade.

    Returns int(PRESTIGE_THRESHOLD * factor) if the 'threshold' kind upgrade is
    bought, otherwise returns PRESTIGE_THRESHOLD unchanged. Result is always int.
    """
    idx = next((i for i, p in enumerate(PRESTIGE_SHOP) if p.kind == 'threshold'), None)
    if idx is not None and state.prestige_shop_bought[idx]:
        return int(PRESTIGE_THRESHOLD * PRESTIGE_SHOP[idx].factor)
    return PRESTIGE_THRESHOLD
