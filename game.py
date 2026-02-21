#!/usr/bin/env python3
"""Idle Clicker — Phase 2: Generators and Save.

Run with: python game.py
No external dependencies required.
"""
import sys
import os
import time
import atexit
import signal

from state import GameState, GENERATORS, generator_cost, _recalculate_pps
from input import KBHit
from save import save, load
import renderer


TICK_INTERVAL = 0.05    # 20 Hz
STATUS_DURATION = 20    # ticks = 1 second at 20 Hz


def _handle_input(state: GameState, kb: KBHit) -> None:
    """Drain all waiting keypresses and update state."""
    while kb.kbhit():
        ch = kb.getch()
        if ch == ' ':
            state.points += 1          # 1 point per click
        elif ch in ('q', 'Q'):
            state.running = False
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


def _game_loop(state: GameState, kb: KBHit) -> None:
    """Run until state.running is False."""
    last_tick = time.perf_counter()

    while state.running:
        # --- Input (always — not gated by tick) ---
        _handle_input(state, kb)

        # --- Tick gate ---
        now = time.perf_counter()
        if now - last_tick >= TICK_INTERVAL:
            last_tick = now

            # Passive income — int cast preserves points-as-int invariant (GEN-03)
            state.points += int(state.pts_per_sec * TICK_INTERVAL)

            # Status timer countdown
            if state.status_timer > 0:
                state.status_timer -= 1
                if state.status_timer == 0:
                    state.status_msg = ''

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
