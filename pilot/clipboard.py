"""Copy text to, and read text from, the Windows clipboard (hand trials only).

This is so you never have to paste anything into the terminal. The helper puts
the text for the chat on the clipboard. You copy the model's reply with the
chat app's copy button, and the helper reads it from the clipboard.

Windows only: uses clip.exe to write and PowerShell's Get-Clipboard to read.
"""

import subprocess


def copy_text(text):
    """Put text on the clipboard. Returns True if it worked."""
    try:
        # clip.exe reads UTF-16 (little-endian, no byte-order mark), so dashes and accents survive.
        subprocess.run(["clip"], input=text.encode("utf-16-le"), check=True)
        return True
    except (OSError, subprocess.CalledProcessError):
        return False


def read_text():
    """Text currently on the clipboard ("" if empty). Raises OSError if it cannot be read."""
    command = ("[Console]::OutputEncoding = [System.Text.Encoding]::UTF8; "
               "$t = Get-Clipboard -Raw; if ($t) { [Console]::Write($t) }")
    result = subprocess.run(["powershell", "-NoProfile", "-NonInteractive", "-Command", command],
                            capture_output=True, check=False)
    if result.returncode != 0:
        raise OSError(result.stderr.decode("utf-8", "replace").strip() or "could not read the clipboard")
    return result.stdout.decode("utf-8").replace("\r\n", "\n").strip()


def check_new_reply(text, last_copied, earlier_replies):
    """Why this clipboard text is probably not a new model reply, or "" if it looks fine."""
    if not text.strip():
        return "The clipboard is empty."
    if last_copied and text.strip() == last_copied.strip():
        return "The clipboard still holds the text the helper gave you to paste, not the model's reply."
    if any(text.strip() == r.strip() for r in earlier_replies):
        return "The clipboard holds a reply you already gave the helper."
    return ""
