"""save.py — Atomic JSON persistence for idle clicker game state.

save(state): write points + owned to savegame.json using temp-file + os.replace().
load():       read savegame.json; return fresh GameState() if absent or corrupted.
"""
import json
import os
import tempfile
from pathlib import Path

from state import GameState, GENERATORS, _recalculate_pps

SAVE_PATH = Path(__file__).parent / 'savegame.json'

# Fields intentionally NOT saved (derived or ephemeral):
#   pts_per_sec  — derived from owned; recalculated on load
#   running      — always True on fresh start
#   status_msg   — ephemeral UI state; must not bleed into next session
#   status_timer — ephemeral UI state; must not bleed into next session


def save(state: GameState) -> None:
    """Atomically write game state to savegame.json.

    Uses mkstemp + os.replace(): if interrupted mid-write, the original
    save file is never corrupted (SAVE-03).
    """
    data = {
        'points': state.points,
        'owned': state.owned,
    }
    payload = json.dumps(data, indent=2)

    tmp_fd, tmp_path = tempfile.mkstemp(
        dir=SAVE_PATH.parent,
        suffix='.tmp',
    )
    try:
        with os.fdopen(tmp_fd, 'w') as tmp_f:
            tmp_f.write(payload)
        os.replace(tmp_path, SAVE_PATH)   # atomic overwrite (POSIX + Windows 3.3+)
    except Exception:
        # Clean up orphaned temp file; never corrupt the existing save
        try:
            os.unlink(tmp_path)
        except OSError:
            pass
        raise


def load() -> GameState:
    """Load saved state, or return fresh GameState if save absent or corrupted.

    pts_per_sec is derived from owned and recalculated after load (never saved).
    Broad exception handling: save corruption must never crash the game.
    """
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
        _recalculate_pps(state)   # rebuild derived pts_per_sec from owned counts
        return state
    except (json.JSONDecodeError, KeyError, TypeError, ValueError):
        # Corrupted or schema-mismatched save: start fresh silently
        return GameState()
