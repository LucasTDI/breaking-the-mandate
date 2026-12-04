"""Read what you type in the terminal, and throw away stray pasted text (hand trials only).

Why this exists: if you paste a model's reply into the terminal by mistake, the
terminal hands it to the program one line at a time. Each line would then be
taken as an answer to the next question ("press Enter", "Y/N", ...). This module
reads the terminal in the background, so the helper can see when several lines
arrived at once and discard the leftovers before asking its next question.
"""

import queue
import sys
import threading
import time


class Keyboard:
    def __init__(self, stream=None):
        self.stream = stream or sys.stdin
        self.lines = queue.Queue()
        threading.Thread(target=self._read, daemon=True).start()

    def _read(self):
        while True:
            line = self.stream.readline()
            if not line:            # the terminal was closed (end of input)
                self.lines.put(None)
                return
            self.lines.put(line.rstrip("\r\n"))

    def read_line(self, prompt=""):
        """Show the prompt and wait for one line. Ctrl+C still works while waiting."""
        print(prompt, end="", flush=True)
        while True:
            try:
                line = self.lines.get(timeout=0.2)
            except queue.Empty:
                continue
            if line is None:
                raise EOFError
            return line

    def discard_waiting(self, settle=0.5):
        """Throw away any lines already waiting (the rest of a paste). Returns how many were discarded."""
        discarded = 0
        deadline = time.monotonic() + settle
        while time.monotonic() < deadline:
            try:
                line = self.lines.get(timeout=0.05)
            except queue.Empty:
                continue
            if line is None:
                self.lines.put(None)
                break
            discarded += 1
            deadline = time.monotonic() + settle  # a paste may still be arriving
        return discarded
