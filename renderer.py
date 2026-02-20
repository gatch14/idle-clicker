import sys
import shutil
import os
import ctypes

from utils import format_number
from state import GameState

# ANSI escape sequences
HIDE_CURSOR = '\x1b[?25l'   # hide cursor during rendering
SHOW_CURSOR = '\x1b[?25h'   # restore cursor on exit
ALT_ENTER   = '\x1b[?1049h' # enter alternate screen buffer
ALT_EXIT    = '\x1b[?1049l' # exit alternate screen buffer
CURSOR_HOME = '\x1b[H'      # move cursor to row 1, col 1
ERASE_DOWN  = '\x1b[J'      # erase from cursor to end of screen
ERASE_ALL   = '\x1b[2J'    # erase entire screen (used on resize to clear ghost text)

_last_size: tuple[int, int] = (0, 0)


def _enable_windows_ansi() -> bool:
    """Enable ENABLE_VIRTUAL_TERMINAL_PROCESSING on Windows. No-op on POSIX."""
    if os.name != 'nt':
        return True
    kernel32 = ctypes.WinDLL('kernel32', use_last_error=True)
    handle = kernel32.GetStdHandle(-11)  # STD_OUTPUT_HANDLE
    mode = ctypes.c_ulong()
    if not kernel32.GetConsoleMode(handle, ctypes.byref(mode)):
        return False  # not a real console (e.g. redirected); degrade gracefully
    return bool(kernel32.SetConsoleMode(handle, mode.value | 0x0004))


def _build_frame(state: GameState, cols: int, rows: int) -> str:
    """Build the complete frame string for one render tick."""
    pts_str  = format_number(state.points)
    pps_str  = f'{state.pts_per_sec:.1f}'
    line1    = f'Points: {pts_str}'.center(cols)
    line2    = f'Points/sec: {pps_str}'.center(cols)
    footer   = '[SPACE] Click  [Q] Quit'.center(cols)

    content_height = 4  # line1, line2, blank, footer
    top_pad = max(0, (rows - content_height) // 2)

    parts = []
    for _ in range(top_pad):
        parts.append('\n')
    parts.append(line1 + '\n')
    parts.append(line2 + '\n')
    parts.append('\n')        # blank separator
    parts.append(footer)      # no trailing newline — ERASE_DOWN clears rest
    return ''.join(parts)


def setup() -> None:
    """Enable ANSI (Windows), enter alternate screen, hide cursor."""
    _enable_windows_ansi()
    sys.stdout.write(ALT_ENTER + HIDE_CURSOR)
    sys.stdout.flush()


def render(state: GameState) -> None:
    """Overwrite screen in-place. Called every game tick."""
    global _last_size
    cols, rows = shutil.get_terminal_size(fallback=(80, 24))
    size = (cols, rows)
    clear = ERASE_ALL if size != _last_size else ''
    _last_size = size
    frame = _build_frame(state, cols, rows)
    sys.stdout.write(clear + CURSOR_HOME + frame + ERASE_DOWN)
    sys.stdout.flush()


def cleanup() -> None:
    """Restore cursor and exit alternate screen buffer."""
    sys.stdout.write(SHOW_CURSOR + ALT_EXIT)
    sys.stdout.flush()
