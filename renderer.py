import sys
import shutil
import os
import ctypes

from utils import format_number
from state import (GameState, GENERATORS, UPGRADES, PRESTIGE_SHOP,
                   generator_cost, prestige_bonus, effective_prestige_threshold)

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

    # --- Prestige stats line (PRES-03: always visible even at prestige_count=0) ---
    bonus = prestige_bonus(state.prestige_count)
    line_prestige = f'Prestige: {state.prestige_count}  Bonus: x{bonus:.2f}'.center(cols)

    # --- Achievements counter (RETN-02: always visible, shows N/M count) ---
    ach_count = sum(state.achievements_unlocked)
    ach_total = len(state.achievements_unlocked)
    line_achievements = f'Achievements: {ach_count}/{ach_total}'.center(cols)

    # --- PP balance row (Phase 6: always visible even at 0) ---
    line_pp = f'PP: {state.pp_balance}'.center(cols)

    # --- Generator rows ---
    gen_header = 'Generators:'.center(cols)
    gen_rows = []
    for i, gen in enumerate(GENERATORS):
        owned = state.owned[i]
        cost  = generator_cost(gen, owned)
        affordable = state.points >= cost
        gen_rows.append(_format_gen_row(gen, owned, cost, affordable, cols))

    # --- Upgrade section (UPG-01, UPG-02: always 4 rows, bought shows [OWNED]) ---
    upg_header = 'Upgrades:'.center(cols)
    upg_rows = []
    for i, upg in enumerate(UPGRADES):
        bought = state.upgrades_bought[i]
        if bought:
            row = DIM + f'  [{upg.hotkey.upper()}] {upg.name:<16}  [OWNED]' + RESET
        else:
            affordable = state.points >= upg.cost
            style = BOLD if affordable else DIM
            row = style + f'  [{upg.hotkey.upper()}] {upg.name:<16}  Cost:{format_number(upg.cost):>8}  x{upg.factor:.0f} {upg.kind}' + RESET
        upg_rows.append(row)

    # --- Prestige Shop section (Phase 6: 3 rows, always shown, [OWNED] when bought) ---
    pshop_header = 'Prestige Shop (PP):'.center(cols)
    pshop_rows = []
    for i, pshop in enumerate(PRESTIGE_SHOP):
        bought = state.prestige_shop_bought[i]
        if bought:
            row = DIM + f'  [{pshop.hotkey}] {pshop.name:<14}  [OWNED]' + RESET
        else:
            affordable = state.pp_balance >= pshop.cost
            style = BOLD if affordable else DIM
            row = style + f'  [{pshop.hotkey}] {pshop.name:<14}  Cost:{pshop.cost}PP  {pshop.description}' + RESET
        pshop_rows.append(row)

    # --- Prestige trigger row (PRES-03: always visible) ---
    eff_threshold = effective_prestige_threshold(state)
    prestige_available = state.total_earned >= eff_threshold
    pres_style = BOLD if prestige_available else DIM
    pres_row = pres_style + f'  [P] Prestige  (need {format_number(eff_threshold)} earned)' + RESET

    # --- Status message (brief "Not enough points" etc.) ---
    status_line = state.status_msg.center(cols) if state.status_msg else ''

    # --- Footer ---
    upg_hints = '  '.join(f'[{u.hotkey.upper()}] {u.name}' for u in UPGRADES)
    gen_hints = '  '.join(f'[{g.hotkey.upper()}] Buy {g.name}' for g in GENERATORS)
    pshop_hints = '  '.join(f'[{p.hotkey}] {p.name}' for p in PRESTIGE_SHOP)
    footer = f'[SPACE] Click  [Q] Quit  [P] Prestige  |  {gen_hints}  |  {upg_hints}  |  {pshop_hints}'.center(cols)

    # --- Assemble lines list (for dynamic height calculation) ---
    lines = [
        line_points,
        line_pps,
        line_prestige,        # PRES-03
        line_achievements,    # RETN-02: always visible, shows N/M count
        line_pp,              # Phase 6: PP balance row (always visible)
        '',
        gen_header,
        *gen_rows,
        '',
        upg_header,           # UPG-01, UPG-02
        *upg_rows,
        '',                   # blank separator before prestige shop
        pshop_header,         # Phase 6: Prestige Shop header
        *pshop_rows,          # Phase 6: 3 shop rows
        pres_row,             # PRES-01 trigger hint
        status_line if status_line else '',   # height-stable placeholder
        '',
        footer,
    ]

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
