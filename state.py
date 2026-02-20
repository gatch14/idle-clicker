from dataclasses import dataclass


@dataclass
class GameState:
    points: int = 0
    pts_per_sec: float = 0.0
    running: bool = True
