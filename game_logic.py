"""Pure game rules and persistence.

Deliberately free of tkinter imports so every rule in here can be exercised
by tests without opening a window. See tests/test_game.py.
"""

from __future__ import annotations

import json
from pathlib import Path

Rect = tuple[float, float, float, float]


# ══════════════════════════════════════════════════════════════════
#  THEME
# ══════════════════════════════════════════════════════════════════

class ThemeManager:
    _THEMES = {
        'light': dict(bg='#FFFFFF', fg='#000000',
                      btn_bg='#000000', btn_fg='#FFFFFF',
                      canvas_bg='#FFFFFF'),
        'dark':  dict(bg='#111111', fg='#FFFFFF',
                      btn_bg='#FFFFFF', btn_fg='#000000',
                      canvas_bg='#111111'),
    }

    def __init__(self, mode: str = 'light'):
        self._mode = mode if mode in self._THEMES else 'light'

    @property
    def mode(self) -> str:
        return self._mode

    def get(self) -> dict[str, str]:
        return self._THEMES[self._mode]

    def toggle(self) -> str:
        self._mode = 'dark' if self._mode == 'light' else 'light'
        return self._mode

    def is_dark(self) -> bool:
        return self._mode == 'dark'


# ══════════════════════════════════════════════════════════════════
#  SCORE
# ══════════════════════════════════════════════════════════════════

class ScoreManager:
    TARGET = 450
    MAX_LIVES = 5
    COMBO_STEP = 3       # clean catches needed per multiplier step
    MAX_MULTIPLIER = 4

    def __init__(self, difficulty: str):
        self.score = 0
        self.lives = 5 if difficulty == 'easy' else 3
        self.combo = 0

    @property
    def multiplier(self) -> int:
        return min(1 + self.combo // self.COMBO_STEP, self.MAX_MULTIPLIER)

    def catch(self, value: int, life_delta: int = 0) -> int:
        """Apply a caught object. Returns the points actually awarded.

        The multiplier only rewards positive values, so a big combo never
        makes catching trash profitable.
        """
        # Scored at the multiplier already earned, then the streak advances,
        # so the step-up rewards the catch after it rather than itself.
        gained = value * self.multiplier if value > 0 else value
        if life_delta < 0:
            self.combo = 0
        else:
            self.combo += 1

        self.score = max(0, self.score + gained)
        self.lives = min(self.MAX_LIVES, self.lives + life_delta)
        return gained

    def miss(self) -> None:
        """A useful object hit the floor: combo breaks, nothing else."""
        self.combo = 0

    @property
    def game_over(self) -> bool:
        return self.lives <= 0

    @property
    def win(self) -> bool:
        return self.score >= self.TARGET


def fall_speed(base: float, score: float) -> float:
    """Objects speed up as the score climbs, capped at twice the base."""
    return base + min(score / 180.0, base)


def rects_overlap(a: Rect, b: Rect) -> bool:
    """Axis-aligned overlap test. Rects are (x1, y1, x2, y2)."""
    ax1, ay1, ax2, ay2 = a
    bx1, by1, bx2, by2 = b
    return ax1 < bx2 and ax2 > bx1 and ay1 < by2 and ay2 > by1


# ══════════════════════════════════════════════════════════════════
#  PERSISTENCE
# ══════════════════════════════════════════════════════════════════

class SaveData:
    """Best scores plus theme/sound preferences, stored as one JSON file.

    Every filesystem failure degrades to in-memory state rather than
    crashing the game: a save file is a convenience, not a dependency.
    """

    def __init__(self, path: Path):
        self.path = Path(path)
        self._data: dict = {}
        try:
            loaded = json.loads(self.path.read_text(encoding='utf-8'))
            if isinstance(loaded, dict):
                self._data = loaded
        except (OSError, ValueError):
            pass          # missing or corrupt file: start fresh

    def _flush(self) -> None:
        try:
            self.path.write_text(json.dumps(self._data, indent=2),
                                 encoding='utf-8')
        except OSError:
            pass          # read-only location: keep going in memory

    def get(self, key: str, default=None):
        return self._data.get(key, default)

    def set(self, key: str, value) -> None:
        self._data[key] = value
        self._flush()

    def best(self, difficulty: str) -> int:
        try:
            return int(self._data.get('best', {}).get(difficulty, 0))
        except (AttributeError, TypeError, ValueError):
            return 0

    def submit(self, difficulty: str, score: int) -> bool:
        """Record a run. Returns True when it beat the previous best."""
        if score <= self.best(difficulty):
            return False
        best = self._data.get('best')
        if not isinstance(best, dict):
            best = {}
        best[difficulty] = int(score)
        self._data['best'] = best
        self._flush()
        return True
