import sys
import shutil
import os
import ctypes

from utils import format_number
from state import GameState, GENERATORS, generator_cost

# ANSI escape sequences
HIDE_CURSOR = '\x1b[?25l'   # hide cursor during rendering
SHOW_CURSOR = '\x1b[?25h'   # restore cursor on exit
ALT_ENTER   = '\x1b[?1049h' # enter alternate screen buffer
ALT_EXIT    = '\x1b[?1049l' # exit alternate screen buffer
CURSOR_HOME = '\x1b[H'      # move cursor to row 1, col 1
ERASE_DOWN  = '\x1b[J'      # erase from cursor to end of screen
ERASE_ALL   = '\x1b[2J'    # erase entire screen (used on resize to clear ghost text)

BOLD  = '\x1b[1m'   # bold — affordable generator rows
DIM   = '\x1b[2m'   # dim/faint — unaffordable generator rows
RESET = '\x1b[0m'   # reset all styles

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


def _format_gen_row(gen, owned: int, cost: int, affordable: bool, cols: int) -> str:
    """Format one generator row with affordability highlight.

    Format: [X] Name        Cost: XXXXX  PPS:X.X  Owned:N
    Style:  BOLD if affordable, DIM if not. RESET always appended (no style bleed).
    """
    tag  = f'[{gen.hotkey.upper()}]'
    row  = f'  {tag} {gen.name:<10}  Cost:{format_number(cost):>8}  PPS:{gen.pps:.1f}  Owned:{owned}'
    style = BOLD if affordable else DIM
    return style + row + RESET


def _build_frame(state: GameState, cols: int, rows: int) -> str:
    """Build the complete frame string for one render tick."""
    # --- Stats block ---
    pts_str = format_number(state.points)
    pps_str = f'{state.pts_per_sec:.1f}'
    line_points = f'Points: {pts_str}'.center(cols)
    line_pps    = f'PTS/SEC: {pps_str}'.center(cols)

    # --- Generator rows ---
    gen_header = 'Generators:'.center(cols)
    gen_rows = []
    for i, gen in enumerate(GENERATORS):
        owned = state.owned[i]
        cost  = generator_cost(gen, owned)
        affordable = state.points >= cost
        gen_rows.append(_format_gen_row(gen, owned, cost, affordable, cols))

    # --- Status message (brief "Not enough points" etc.) ---
    status_line = state.status_msg.center(cols) if state.status_msg else ''

    # --- Footer ---
    hotkey_hints = '  '.join(f'[{g.hotkey.upper()}] Buy {g.name}' for g in GENERATORS)
    footer = f'[SPACE] Click  [Q] Quit  |  {hotkey_hints}'.center(cols)

    # --- Assemble lines list (for dynamic height calculation) ---
    lines = []
    lines.append(line_points)
    lines.append(line_pps)
    lines.append('')                        # blank separator
    lines.append(gen_header)
    lines.extend(gen_rows)
    if status_line:
        lines.append(status_line)
    else:
        lines.append('')                    # placeholder keeps height stable
    lines.append('')                        # blank before footer
    lines.append(footer)

    content_height = len(lines)
    top_pad = max(0, (rows - content_height) // 2)

    parts = ['\n' * top_pad] if top_pad > 0 else []
    parts.extend(line + '\n' for line in lines[:-1])
    parts.append(lines[-1])                # footer: no trailing newline — ERASE_DOWN clears rest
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
