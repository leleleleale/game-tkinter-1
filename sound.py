"""Beeps through winsound, the one audio API already in the stdlib.

No pygame, no assets, no mixer to initialise. On any platform without
winsound (Linux, macOS) every call is a silent no-op.
"""

from __future__ import annotations

import threading

try:
    import winsound
except ImportError:                    # not Windows
    winsound = None                    # type: ignore[assignment]

# (frequency Hz, duration ms) sequences, one per game event.
_TONES: dict[str, list[tuple[int, int]]] = {
    'catch':   [(880, 35)],
    'combo':   [(1046, 30), (1318, 45)],
    'bad':     [(160, 110)],
    'life':    [(784, 40), (1046, 70)],
    'powerup': [(660, 35), (880, 35), (1174, 60)],
    'win':     [(659, 90), (784, 90), (1046, 170)],
    'lose':    [(330, 140), (247, 220)],
}

enabled = True


def available() -> bool:
    return winsound is not None


def play(event: str) -> None:
    """Fire and forget. Beep() blocks, so it never runs on the UI thread."""
    if not (enabled and winsound):
        return
    tones = _TONES.get(event)
    if tones:
        threading.Thread(target=_beep, args=(tones,), daemon=True).start()


def _beep(tones: list[tuple[int, int]]) -> None:
    for freq, ms in tones:
        try:
            winsound.Beep(freq, ms)
        except (RuntimeError, ValueError):
            return                     # no audio device: stay quiet
