"""Everything drawn on the play canvas: falling items, basket, score popups."""

from __future__ import annotations

import tkinter as tk

from game_logic import Rect


# ══════════════════════════════════════════════════════════════════
#  FALLING OBJECTS  (Base + Subclasses)
# ══════════════════════════════════════════════════════════════════

class FallingObject:
    """Abstract base for all items that fall from the sky.

    Subclasses declare their stats as class attributes and draw themselves
    in _draw(). The score text painted onto the art comes from label(), so
    the number a player sees can never drift from score_value.
    """

    name        = '?'
    score_value = 0
    life_delta  = 0        # lives granted (+) or taken (-) when caught
    powerup     = None     # name of the power-up granted, if any
    width       = 30
    height      = 30

    def __init__(self, canvas: tk.Canvas, x: float, y: float,
                 theme: dict[str, str]):
        self.canvas = canvas
        self.x      = x
        self.y      = y
        self.theme  = theme
        self._ids: list[int] = []
        self._draw()

    # ── override in subclasses ────────────────
    def _draw(self) -> None:
        pass

    # ── stats ─────────────────────────────────
    @classmethod
    def label(cls) -> str:
        """The score badge, always derived from score_value."""
        return f"+{cls.score_value}" if cls.score_value >= 0 else str(cls.score_value)

    @classmethod
    def is_good(cls) -> bool:
        return cls.score_value >= 0 and cls.life_delta >= 0

    # ── helpers ───────────────────────────────
    def _reg(self, *ids: int) -> None:
        """Register canvas item IDs for later deletion/movement."""
        self._ids.extend(ids)

    def _badge(self, x: float, y: float, size: int = 6) -> int:
        fill = self.theme['canvas_bg']
        return self.canvas.create_text(x, y, text=self.label(),
                                       font=("Courier", size, "bold"), fill=fill)

    def move(self, dx: float, dy: float) -> None:
        self.x += dx
        self.y += dy
        for cid in self._ids:
            self.canvas.move(cid, dx, dy)

    def delete(self) -> None:
        for cid in self._ids:
            self.canvas.delete(cid)
        self._ids.clear()

    @property
    def rect(self) -> Rect:
        hw = self.width / 2
        return (self.x - hw, self.y, self.x + hw, self.y + self.height)

    @property
    def bottom(self) -> float:
        return self.y + self.height

    @property
    def center_x(self) -> float:
        return self.x


# ──────────────────────────────────────────────────────────────────
class Pencil(FallingObject):
    """Pensil"""
    name        = 'Pensil'
    score_value = 10
    width       = 10
    height      = 46

    def _draw(self):
        fg, bg, cv = self.theme['fg'], self.theme['canvas_bg'], self.canvas
        cx, y = self.x, self.y
        self._reg(
            # eraser cap (top)
            cv.create_rectangle(cx-5, y,    cx+5, y+8,  fill=bg, outline=fg, width=2),
            # body
            cv.create_rectangle(cx-5, y+8,  cx+5, y+36, fill=fg, outline=fg),
            # pointed tip
            cv.create_polygon( cx-5, y+36, cx+5, y+36, cx, y+46, fill=fg, outline=fg),
            # center groove on body
            cv.create_line(cx, y+10, cx, y+34, fill=bg, width=1),
            self._badge(cx, y+22),
        )


# ──────────────────────────────────────────────────────────────────
class Book(FallingObject):
    """Buku"""
    name        = 'Buku'
    score_value = 25
    width       = 38
    height      = 32

    def _draw(self):
        fg, bg, cv = self.theme['fg'], self.theme['canvas_bg'], self.canvas
        cx, y = self.x, self.y
        self._reg(
            cv.create_rectangle(cx-19, y, cx+19, y+32, fill=fg, outline=fg),   # body
            cv.create_rectangle(cx-19, y, cx-11, y+32, fill=bg, outline=fg),   # spine
            *[cv.create_line(cx-9, y+i*8+5, cx+17, y+i*8+5,                    # page lines
                             fill=bg, width=1) for i in range(3)],
            self._badge(cx+2, y+26),
        )


# ──────────────────────────────────────────────────────────────────
class Eraser(FallingObject):
    """Penghapus"""
    name        = 'Penghapus'
    score_value = 17
    width       = 34
    height      = 20

    def _draw(self):
        fg, bg, cv = self.theme['fg'], self.theme['canvas_bg'], self.canvas
        cx, y = self.x, self.y
        self._reg(
            cv.create_rectangle(cx-17, y, cx+17, y+20, fill=fg, outline=fg),   # outer
            cv.create_rectangle(cx-17, y, cx+1,  y+20, fill=bg, outline=fg),   # label strip
            self._badge(cx+9, y+10),
        )


# ──────────────────────────────────────────────────────────────────
class Ruler(FallingObject):
    """Penggaris"""
    name        = 'Penggaris'
    score_value = 23
    width       = 56
    height      = 16

    def _draw(self):
        fg, bg, cv = self.theme['fg'], self.theme['canvas_bg'], self.canvas
        cx, y = self.x, self.y
        self._reg(
            cv.create_rectangle(cx-28, y, cx+28, y+14, fill=fg, outline=fg),   # body
            cv.create_line(cx-28, y+7, cx+28, y+7, fill=bg, width=1),          # center line
            *[cv.create_line(cx-23+i*10, y, cx-23+i*10, y+7,                   # tick marks
                             fill=bg, width=1) for i in range(6)],
            self._badge(cx, y+11),
        )


# ──────────────────────────────────────────────────────────────────
class Heart(FallingObject):
    """Nyawa · pulihkan 1 nyawa"""
    name        = 'Nyawa'
    score_value = 5
    life_delta  = 1
    width       = 26
    height      = 26

    def _draw(self):
        fg, bg, cv = self.theme['fg'], self.theme['canvas_bg'], self.canvas
        cx, y = self.x, self.y
        self._reg(
            cv.create_oval(cx-12, y, cx-1, y+12, fill=fg, outline=fg),         # left lobe
            cv.create_oval(cx+1, y, cx+12, y+12, fill=fg, outline=fg),         # right lobe
            cv.create_polygon(cx-12, y+7, cx+12, y+7, cx, y+26,
                              fill=fg, outline=fg),                            # point
            cv.create_text(cx, y+10, text="♥", font=("Courier", 8, "bold"), fill=bg),
        )


# ──────────────────────────────────────────────────────────────────
class Magnet(FallingObject):
    """Magnet · tarik objek ke keranjang selama beberapa detik"""
    name        = 'Magnet'
    score_value = 0
    powerup     = 'magnet'
    width       = 28
    height      = 28

    def _draw(self):
        fg, bg, cv = self.theme['fg'], self.theme['canvas_bg'], self.canvas
        cx, y = self.x, self.y
        self._reg(
            cv.create_arc(cx-14, y, cx+14, y+28, start=0, extent=180,
                          style='arc', outline=fg, width=8),                   # horseshoe
            cv.create_rectangle(cx-14, y+14, cx-6, y+28, fill=fg, outline=fg), # left pole
            cv.create_rectangle(cx+6, y+14, cx+14, y+28, fill=fg, outline=fg), # right pole
            cv.create_rectangle(cx-14, y+23, cx-6, y+28, fill=bg, outline=fg), # left tip
            cv.create_rectangle(cx+6, y+23, cx+14, y+28, fill=bg, outline=fg), # right tip
        )


# ──────────────────────────────────────────────────────────────────
class Trash(FallingObject):
    """Sampah · -20 poin & -1 nyawa"""
    name        = 'Sampah'
    score_value = -20
    life_delta  = -1
    width       = 30
    height      = 38

    def _draw(self):
        fg, bg, cv = self.theme['fg'], self.theme['canvas_bg'], self.canvas
        cx, y = self.x, self.y
        self._reg(
            # bag tie
            cv.create_polygon(cx-3, y, cx+3, y, cx+7, y+9, cx-7, y+9,
                              fill=fg, outline=fg),
            # bag body
            cv.create_oval(cx-15, y+7, cx+15, y+38, fill=fg, outline=fg),
            # X marks
            cv.create_line(cx-8, y+16, cx+8, y+30, fill=bg, width=2),
            cv.create_line(cx+8, y+16, cx-8, y+30, fill=bg, width=2),
            self._badge(cx, y+34),
        )


# ──────────────────────────────────────────────────────────────────
class Bomb(FallingObject):
    """Bom · -40 poin & -2 nyawa · hanya muncul di skor tinggi"""
    name        = 'Bom'
    score_value = -40
    life_delta  = -2
    width       = 28
    height      = 36

    def _draw(self):
        fg, bg, cv = self.theme['fg'], self.theme['canvas_bg'], self.canvas
        cx, y = self.x, self.y
        self._reg(
            cv.create_oval(cx-14, y+8, cx+14, y+36, fill=fg, outline=fg),      # body
            cv.create_rectangle(cx-4, y+3, cx+4, y+10, fill=fg, outline=fg),   # cap
            cv.create_line(cx+3, y+6, cx+11, y, fill=fg, width=2),             # fuse
            cv.create_oval(cx-9, y+14, cx-3, y+20, fill=bg, outline=bg),       # shine
            self._badge(cx+1, y+28),
        )


# ══════════════════════════════════════════════════════════════════
#  SPAWN TABLE
# ══════════════════════════════════════════════════════════════════

# (class, weight at score 0, weight change per 100 points)
SPAWN_TABLE: list[tuple[type[FallingObject], float, float]] = [
    (Pencil,  22.0, -1.5),
    (Book,    17.0,  0.0),
    (Eraser,  20.0, -1.0),
    (Ruler,   16.0,  0.5),
    (Trash,   10.0,  2.0),
    (Heart,    3.0, -0.3),
    (Magnet,   3.0,  0.0),
    (Bomb,     0.0,  1.6),
]

ALL_CLASSES = [row[0] for row in SPAWN_TABLE]


def spawn_weights(score: float) -> tuple[list[type[FallingObject]], list[float]]:
    """Weights drift with the score: fewer freebies, more hazards.

    Bombs start at weight 0 so the opening minute stays readable.
    """
    step = score / 100.0
    classes = [cls for cls, _, _ in SPAWN_TABLE]
    weights = [max(0.0, base + drift * step) for _, base, drift in SPAWN_TABLE]
    return classes, weights


# ══════════════════════════════════════════════════════════════════
#  BASKET
# ══════════════════════════════════════════════════════════════════

class Basket:
    WIDTH  = 78
    HEIGHT = 34
    SPEED  = 22
    MOUTH  = 16     # height of the catching band at the top of the basket
    TAG    = 'basket'

    def __init__(self, canvas, x, y, theme, canvas_w):
        self.canvas = canvas
        self.x      = x
        self.y      = y
        self.theme  = theme
        self._cw    = canvas_w
        self._draw()

    def _draw(self):
        """Draw basket from scratch using canvas TAG for bulk movement."""
        self.canvas.delete(self.TAG)
        fg, bg, cv = self.theme['fg'], self.theme['canvas_bg'], self.canvas
        x, y, hw, h = self.x, self.y, self.WIDTH // 2, self.HEIGHT
        # Trapezoid (wider at top = opening)
        cv.create_polygon(x-hw, y, x+hw, y, x+hw-8, y+h, x-hw+8, y+h,
                          fill=bg, outline=fg, width=2, tags=self.TAG)
        # Horizontal weave lines
        for i in range(1, 3):
            cv.create_line(x-hw+i*3, y+i*12, x+hw-i*3, y+i*12,
                           fill=fg, width=1, tags=self.TAG)
        # Vertical weave lines
        for i in range(-3, 4):
            cv.create_line(x+i*11, y, x+i*9, y+h,
                           fill=fg, width=1, tags=self.TAG)

    def _move_to(self, new_x):
        if new_x != self.x:
            self.canvas.move(self.TAG, new_x - self.x, 0)
            self.x = new_x

    def move_left(self):
        hw = self.WIDTH // 2
        self._move_to(max(hw + 3, self.x - self.SPEED))

    def move_right(self):
        hw = self.WIDTH // 2
        self._move_to(min(self._cw - hw - 3, self.x + self.SPEED))

    def get_rect(self) -> Rect:
        hw = self.WIDTH // 2
        return self.x - hw, self.y, self.x + hw, self.y + self.HEIGHT

    def mouth_rect(self) -> Rect:
        """Only the opening catches: the tapered sides do not."""
        hw = self.WIDTH // 2
        return self.x - hw + 6, self.y, self.x + hw - 6, self.y + self.MOUTH

    def refresh(self, theme):
        self.theme = theme
        self._draw()


# ══════════════════════════════════════════════════════════════════
#  SCORE POPUP  (floating +/- text)
# ══════════════════════════════════════════════════════════════════

class ScorePopup:
    LIFE = 28  # frames before disappearing

    def __init__(self, canvas, x, y, text, theme, size=14):
        self.canvas = canvas
        self._id    = canvas.create_text(
            x, y, text=text,
            font=("Courier", size, "bold"),
            fill=theme['fg']
        )
        self._life  = self.LIFE

    def tick(self):
        self.canvas.move(self._id, 0, -2)
        self._life -= 1

    @property
    def dead(self):
        return self._life <= 0

    def delete(self):
        self.canvas.delete(self._id)
