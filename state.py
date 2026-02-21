from dataclasses import dataclass, field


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


@dataclass
class GameState:
    points: int = 0
    pts_per_sec: float = 0.0
    running: bool = True
    owned: list = field(default_factory=lambda: [0, 0, 0])
    status_msg: str = ''
    status_timer: int = 0


def _recalculate_pps(state: GameState) -> None:
    """Recompute pts_per_sec from owned counts. Call after any purchase."""
    state.pts_per_sec = sum(
        gen.pps * owned
        for gen, owned in zip(GENERATORS, state.owned)
    )
