import os
import sys
import atexit

if os.name == 'nt':
    import msvcrt
else:
    import termios
    import tty
    from select import select


class KBHit:
    """Cross-platform non-blocking keyboard reader.

    Windows: uses msvcrt.kbhit() / msvcrt.getch()
    POSIX:   uses termios cbreak mode + select() to poll stdin
    """

    def __init__(self):
        if os.name != 'nt':
            self.fd = sys.stdin.fileno()
            self._old_settings = termios.tcgetattr(self.fd)
            tty.setcbreak(self.fd)  # disable line buffering + echo; raw char input
            atexit.register(self._restore)

    def _restore(self):
        """Restore POSIX terminal settings. No-op on Windows."""
        if os.name != 'nt':
            termios.tcsetattr(self.fd, termios.TCSAFLUSH, self._old_settings)

    def kbhit(self) -> bool:
        """Return True if a keypress is waiting; never blocks."""
        if os.name == 'nt':
            return msvcrt.kbhit()
        dr, _, _ = select([sys.stdin], [], [], 0)
        return bool(dr)

    def getch(self) -> str:
        """Read and return one character. Call only after kbhit() returns True."""
        if os.name == 'nt':
            ch = msvcrt.getch()
            # msvcrt.getch() returns bytes; decode to str
            # Special keys (arrows, F-keys) return b'\x00' or b'\xe0' followed by
            # a second byte. We ignore special keys — only SPACE and Q matter.
            try:
                return ch.decode('utf-8')
            except UnicodeDecodeError:
                return ''
        return sys.stdin.read(1)
