from dataclasses import dataclass, field
from typing import Callable


@dataclass(frozen=True)
class GeneratorDef:
    name: str
    hotkey: str
    base_cost: int
    pps: float


GROWTH_RATE = 1.15

GENERATORS: tuple = (
    GeneratorDef(name='Cursor',  hotkey='a', base_cost=10,   pps=0.1),
    GeneratorDef(name='Granny',  hotkey='s', base_cost=100,  pps=0.5),
    GeneratorDef(name='Factory', hotkey='d', base_cost=1100, pps=4.0),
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


@dataclass
class GameState:
    points: int = 0
    pts_per_sec: float = 0.0
    running: bool = True
    owned: list = field(default_factory=lambda: [0, 0, 0])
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


def _recalculate_multipliers(state: GameState) -> None:
    """Recompute click_multiplier and gen_multiplier from upgrades_bought.

    Uses multiplicative stacking: each bought upgrade multiplies the running
    product by its factor. Call after any upgrade purchase.
    """
    click_mult: float = 1.0
    gen_mult: float = 1.0
    for upg, bought in zip(UPGRADES, state.upgrades_bought):
        if bought:
            if upg.kind == 'click':
                click_mult *= upg.factor
            elif upg.kind == 'gen':
                gen_mult *= upg.factor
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
    """Perform a prestige reset: increment prestige_count and zero run-state.

    prestige_count is NOT reset — it was just incremented and is permanent.
    Calls _recalculate_pps internally so pts_per_sec is consistent on return.
    """
    state.prestige_count += 1
    # Zero all run-state fields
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
