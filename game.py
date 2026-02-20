#!/usr/bin/env python3
"""Idle Clicker — Phase 1: Core Loop.

Run with: python game.py
No external dependencies required.
"""
import sys
import os
import time
import atexit
import signal

from state import GameState
from input import KBHit
import renderer


TICK_INTERVAL = 0.05  # 20 Hz


def _handle_input(state: GameState, kb: KBHit) -> None:
    """Drain all waiting keypresses and update state."""
    while kb.kbhit():
        ch = kb.getch()
        if ch == ' ':
            state.points += 1          # 1 point per click (Phase 1 flat value)
        elif ch in ('q', 'Q'):
            state.running = False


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
            # Phase 1: no generator tick (pts_per_sec stays 0.0)
            # --- Render ---
            renderer.render(state)

        # Sleep remaining time to yield CPU; compensates for sleep overshoot
        remaining = TICK_INTERVAL - (time.perf_counter() - last_tick)
        time.sleep(max(0.0, remaining))


def main() -> None:
    state = GameState()
    kb = KBHit()

    # Register cleanup for normal and abnormal exits
    def _cleanup():
        renderer.cleanup()
        kb._restore()

    atexit.register(_cleanup)
    signal.signal(signal.SIGINT, lambda *_: (_cleanup(), sys.exit(0)))

    try:
        renderer.setup()
        renderer.render(state)   # Initial render before first tick
        _game_loop(state, kb)
    finally:
        _cleanup()


if __name__ == '__main__':
    main()
