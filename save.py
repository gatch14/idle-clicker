"""save.py — Atomic JSON persistence for idle clicker game state.

save(state): write points + owned + prestige_count + upgrades_bought + total_earned
             + achievements_unlocked + pp_balance + prestige_shop_bought to
             savegame.json using temp-file + os.replace().
load():       read savegame.json; return fresh GameState() if absent or corrupted.

Persisted fields:
  points               — current point total
  owned                — list of generator owned counts
  prestige_count       — number of prestige resets performed (Phase 3)
  upgrades_bought      — list of booleans, one per upgrade (Phase 3)
  total_earned         — cumulative points earned this prestige run (Phase 3)
  achievements_unlocked — list of booleans, one per achievement (Phase 5)
  pp_balance           — prestige point balance (Phase 6)
  prestige_shop_bought  — list of booleans, one per prestige shop item (Phase 6)

Derived fields intentionally NOT saved:
  pts_per_sec     — derived from owned + gen_multiplier + prestige_count; recalculated on load
  click_multiplier — derived from upgrades_bought; recalculated on load
  gen_multiplier  — derived from upgrades_bought; recalculated on load
  running         — always True on fresh start
  status_msg      — ephemeral UI state; must not bleed into next session
  status_timer    — ephemeral UI state; must not bleed into next session
"""
import json
import os
import tempfile
from pathlib import Path

from state import (GameState, GENERATORS, UPGRADES, ACHIEVEMENTS, PRESTIGE_SHOP,
                   _recalculate_pps, _recalculate_multipliers)

SAVE_PATH = Path(__file__).parent / 'savegame.json'


def save(state: GameState) -> None:
    """Atomically write game state to savegame.json.

    Uses mkstemp + os.replace(): if interrupted mid-write, the original
    save file is never corrupted (SAVE-03).
    """
    data = {
        'points': state.points,
        'owned': state.owned,
        'prestige_count': state.prestige_count,
        'upgrades_bought': state.upgrades_bought,
        'total_earned': state.total_earned,
        'achievements_unlocked': state.achievements_unlocked,
        'pp_balance': state.pp_balance,
        'prestige_shop_bought': list(state.prestige_shop_bought),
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


def _sync_achievements(state: GameState) -> None:
    """Silently mark achievements already satisfied on load. No status notifications.

    Handles two cases:
    - New achievements added after a save was made (save missing new indices).
    - Backward-compat load where achievements_unlocked was not in the save at all.
    Does NOT set status_msg — notifications only fire in the live game loop.
    """
    for i, ach in enumerate(ACHIEVEMENTS):
        if not state.achievements_unlocked[i] and ach.condition(state):
            state.achievements_unlocked[i] = True


def load() -> GameState:
    """Load saved state, or return fresh GameState if save absent or corrupted.

    pts_per_sec, click_multiplier, and gen_multiplier are derived and recalculated
    after load (never saved). _recalculate_multipliers must be called before
    _recalculate_pps so gen_multiplier is current when pps is computed.

    Broad exception handling: save corruption must never crash the game.
    Backward-compatible with Phase 2 saves: prestige_count, upgrades_bought,
    and total_earned all have .get() defaults.
    """
    if not SAVE_PATH.exists():
        return GameState()
    try:
        with open(SAVE_PATH, 'r') as f:
            data = json.load(f)
        n = len(GENERATORS)
        n_upgs = len(UPGRADES)
        n_ach = len(ACHIEVEMENTS)
        n_pshop = len(PRESTIGE_SHOP)
        raw_ach = [bool(x) for x in data.get('achievements_unlocked', [])]
        achievements_unlocked = (raw_ach + [False] * n_ach)[:n_ach]
        raw_pshop = [bool(x) for x in data.get('prestige_shop_bought', [])]
        prestige_shop_bought = (raw_pshop + [False] * n_pshop)[:n_pshop]
        state = GameState(
            points=int(data.get('points', 0)),
            owned=[int(x) for x in data.get('owned', [0] * n)][:n],
            prestige_count=int(data.get('prestige_count', 0)),
            upgrades_bought=[bool(x) for x in data.get('upgrades_bought', [False] * n_upgs)][:n_upgs],
            total_earned=int(data.get('total_earned', 0)),
            achievements_unlocked=achievements_unlocked,
            pp_balance=int(data.get('pp_balance', 0)),
            prestige_shop_bought=prestige_shop_bought,
        )
        _recalculate_multipliers(state)   # MUST be before _recalculate_pps
        _recalculate_pps(state)           # depends on gen_multiplier set above
        _sync_achievements(state)         # silent catch-up for new achievements
        return state
    except (json.JSONDecodeError, KeyError, TypeError, ValueError):
        # Corrupted or schema-mismatched save: start fresh silently
        return GameState()
