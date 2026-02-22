#!/usr/bin/env python3
"""Idle Clicker — Phase 3: Upgrades and Prestige.

Run with: python game.py
No external dependencies required.
"""
import sys
import os
import time
import atexit
import signal

from state import (GameState, GENERATORS, UPGRADES, ACHIEVEMENTS, PRESTIGE_HOTKEY,
                   PRESTIGE_SHOP,
                   generator_cost, _recalculate_pps, _recalculate_multipliers,
                   prestige_reset, prestige_bonus, effective_prestige_threshold)
from input import KBHit
from save import save, load
from utils import format_number
import renderer


TICK_INTERVAL = 0.05    # 20 Hz
STATUS_DURATION = 20    # ticks = 1 second at 20 Hz


def _handle_input(state: GameState, kb: KBHit) -> None:
    """Drain all waiting keypresses and update state."""
    while kb.kbhit():
        ch = kb.getch()
        if ch == ' ':
            state.points += state.click_multiplier
            state.total_earned += state.click_multiplier
        elif ch in ('q', 'Q'):
            state.running = False
        elif ch == PRESTIGE_HOTKEY:
            threshold = effective_prestige_threshold(state)
            if state.total_earned >= threshold:
                prestige_reset(state)
                _recalculate_multipliers(state)   # re-apply prestige shop effects after reset
                _recalculate_pps(state)
                state.status_msg = f'Prestige! +1 PP  Bonus: x{prestige_bonus(state.prestige_count):.2f}'
                state.status_timer = STATUS_DURATION * 3
            else:
                needed = threshold - state.total_earned
                state.status_msg = f'Need {format_number(needed)} more pts to prestige'
                state.status_timer = STATUS_DURATION
        else:
            # Generator hotkey dispatch
            for i, gen in enumerate(GENERATORS):
                if ch == gen.hotkey:
                    cost = generator_cost(gen, state.owned[i])
                    if state.points >= cost:
                        state.points -= cost
                        state.owned[i] += 1
                        _recalculate_pps(state)
                        # Silent success: no message, no flash (per CONTEXT.md)
                    else:
                        state.status_msg   = 'Not enough points'
                        state.status_timer = STATUS_DURATION
                    break
            # Upgrade hotkey dispatch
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
            # Prestige shop hotkey dispatch (hotkeys '1','2','3')
            for i, pshop in enumerate(PRESTIGE_SHOP):
                if ch == pshop.hotkey:
                    if state.prestige_shop_bought[i]:
                        state.status_msg = 'Already owned'
                        state.status_timer = STATUS_DURATION
                    elif state.pp_balance >= pshop.cost:
                        state.pp_balance -= pshop.cost
                        state.prestige_shop_bought[i] = True
                        _recalculate_multipliers(state)
                        _recalculate_pps(state)
                        state.status_msg = f'Unlocked: {pshop.name}!'
                        state.status_timer = STATUS_DURATION * 2
                    else:
                        state.status_msg = f'Need {pshop.cost} PP'
                        state.status_timer = STATUS_DURATION
                    break


def _check_achievements(state: GameState) -> None:
    """Check all non-unlocked achievements; notify on first new unlock this tick.

    Skips already-unlocked entries (O(1) per unlocked achievement).
    Only sets status_msg if not already showing — avoids clobbering active messages.
    STATUS_DURATION * 4 gives ~4 seconds for achievement notifications (more significant than errors).
    """
    for i, ach in enumerate(ACHIEVEMENTS):
        if not state.achievements_unlocked[i] and ach.condition(state):
            state.achievements_unlocked[i] = True
            if not state.status_msg:
                state.status_msg = f'Achievement: {ach.name}!'
                state.status_timer = STATUS_DURATION * 4


def _game_loop(state: GameState, kb: KBHit) -> None:
    """Run until state.running is False."""
    last_tick = time.perf_counter()
    partial_points = 0.0  # Fractional accumulator — prevents low pps rounding to 0 per tick

    while state.running:
        # --- Input (always — not gated by tick) ---
        _handle_input(state, kb)

        # --- Tick gate ---
        now = time.perf_counter()
        if now - last_tick >= TICK_INTERVAL:
            last_tick = now

            # Passive income — accumulate fractions so low pps (e.g. 0.1) still earns over time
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

            # Achievement check — after timer so cleared slot can receive notification same tick
            _check_achievements(state)

            # --- Render ---
            renderer.render(state)

        # Sleep remaining time to yield CPU; compensates for sleep overshoot
        remaining = TICK_INTERVAL - (time.perf_counter() - last_tick)
        time.sleep(max(0.0, remaining))


def main() -> None:
    state = load()    # Restore prior session; fallback to fresh GameState() if absent/corrupted
    kb = KBHit()

    # Register cleanup for normal and abnormal exits
    def _cleanup():
        save(state)           # Save before cleanup (SAVE-01)
        renderer.cleanup()
        kb._restore()

    atexit.register(_cleanup)
    signal.signal(signal.SIGINT, lambda *_: (_cleanup(), sys.exit(0)))

    try:
        renderer.setup()
        renderer.render(state)    # Initial render before first tick
        _game_loop(state, kb)
    finally:
        _cleanup()


if __name__ == '__main__':
    main()
