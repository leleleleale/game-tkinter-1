"""Tkinter screens. One class per screen, swapped by App."""

from __future__ import annotations

import random
import tkinter as tk

import sound
from game_logic import ScoreManager, fall_speed, rects_overlap
from game_objects import ALL_CLASSES, Basket, ScorePopup, spawn_weights


# ══════════════════════════════════════════════════════════════════
#  BASE SCREEN
# ══════════════════════════════════════════════════════════════════

class BaseScreen:
    def __init__(self, app):
        self.app   = app
        self.root  = app.root
        self.tm    = app.theme_manager
        self.frame: tk.Frame | None = None

    def show(self):
        t = self.tm.get()
        self.frame = tk.Frame(self.root, bg=t['bg'])
        self.frame.pack(fill='both', expand=True)
        self.build()

    def hide(self):
        if self.frame:
            self.frame.destroy()
            self.frame = None

    def build(self):
        pass

    # ── Widget helpers ────────────────────────
    def _btn(self, parent, text, cmd, *, w=14, h=2, inv=False):
        t = self.tm.get()
        bg = t['bg'] if inv else t['btn_bg']
        fg = t['fg'] if inv else t['btn_fg']
        return tk.Button(
            parent, text=text, command=cmd,
            font=("Courier", 12, "bold"),
            bg=bg, fg=fg,
            activebackground=fg, activeforeground=bg,
            relief='flat', cursor='hand2',
            width=w, height=h,
            highlightthickness=2,
            highlightbackground=t['fg'],
        )

    def _lbl(self, parent, text, sz=13, bold=False, **kw):
        t = self.tm.get()
        return tk.Label(
            parent, text=text,
            font=("Courier", sz, "bold" if bold else "normal"),
            bg=kw.get('bg', t['bg']),
            fg=kw.get('fg', t['fg']),
        )

    def _div(self, parent, w=300, h=2):
        return tk.Frame(parent, bg=self.tm.get()['fg'], width=w, height=h)


# ══════════════════════════════════════════════════════════════════
#  MAIN MENU SCREEN
# ══════════════════════════════════════════════════════════════════

class MainMenuScreen(BaseScreen):
    def build(self):
        t = self.tm.get()
        self.frame.configure(bg=t['bg'])

        wrap = tk.Frame(self.frame, bg=t['bg'])
        wrap.place(relx=0.5, rely=0.48, anchor='center')

        # Title
        self._lbl(wrap, "CATCH\nTHE\nOBJECTS", sz=30, bold=True).pack()
        self._div(wrap, w=300, h=3).pack(pady=16)

        # Menu buttons
        for txt, cmd in [
            ("▶   PLAY",    self.app.show_difficulty),
            ("⚙   SETTING", self.app.show_settings),
            ("✕   EXIT",    self.app.quit),
        ]:
            self._btn(wrap, txt, cmd).pack(pady=7)

        # Footer
        self._lbl(self.frame, "Pixel Edition  •  v2.0", sz=8)\
            .place(relx=0.5, rely=0.97, anchor='s')


# ══════════════════════════════════════════════════════════════════
#  DIFFICULTY SCREEN
# ══════════════════════════════════════════════════════════════════

class DifficultyScreen(BaseScreen):
    def build(self):
        t = self.tm.get()
        self.frame.configure(bg=t['bg'])

        wrap = tk.Frame(self.frame, bg=t['bg'])
        wrap.place(relx=0.5, rely=0.5, anchor='center')

        self._lbl(wrap, "PILIH KESULITAN", sz=20, bold=True).pack()
        self._div(wrap, w=300).pack(pady=10)

        # Difficulty cards
        for label, diff, info in [
            ("★   EASY", 'easy', "5 Nyawa  •  Kecepatan Lambat"),
            ("★★  HARD", 'hard', "3 Nyawa  •  Kecepatan Cepat"),
        ]:
            card = tk.Frame(wrap, bg=t['bg'])
            card.pack(pady=12)
            self._btn(card, label,
                      lambda d=diff: self.app.start_game(d),
                      w=16).pack()
            self._lbl(card, info, sz=9).pack(pady=3)
            best = self.app.save.best(diff)
            self._lbl(card, f"Rekor : {best}", sz=9).pack()

        self._div(wrap, w=300, h=1).pack(pady=12)
        self._btn(wrap, "← KEMBALI", self.app.show_main_menu,
                  inv=True, w=10, h=1).pack()


# ══════════════════════════════════════════════════════════════════
#  SETTINGS SCREEN
# ══════════════════════════════════════════════════════════════════

class SettingsScreen(BaseScreen):
    def build(self):
        t = self.tm.get()
        self.frame.configure(bg=t['bg'])

        wrap = tk.Frame(self.frame, bg=t['bg'])
        wrap.place(relx=0.5, rely=0.5, anchor='center')

        self._lbl(wrap, "PENGATURAN", sz=20, bold=True).pack()
        self._div(wrap, w=220).pack(pady=10)

        # Theme section
        self._lbl(wrap, "TEMA", sz=14, bold=True).pack(pady=(18, 5))
        mode = "GELAP (Dark)" if self.tm.is_dark() else "TERANG (Light)"
        self._lbl(wrap, f"Saat ini : {mode}", sz=10).pack()

        nxt = "→ Ganti ke LIGHT" if self.tm.is_dark() else "→ Ganti ke DARK"
        self._btn(wrap, nxt, self.app.toggle_theme, w=18).pack(pady=8)

        # Sound section
        self._lbl(wrap, "SUARA", sz=14, bold=True).pack(pady=(14, 5))
        if sound.available():
            state = "AKTIF" if sound.enabled else "MATI"
            self._lbl(wrap, f"Saat ini : {state}", sz=10).pack()
            self._btn(wrap, "→ Matikan" if sound.enabled else "→ Nyalakan",
                      self.app.toggle_sound, w=18).pack(pady=8)
        else:
            self._lbl(wrap, "Tidak tersedia di OS ini", sz=10).pack(pady=8)

        self._div(wrap, w=220, h=1).pack(pady=14)
        self._btn(wrap, "← KEMBALI", self.app.show_main_menu,
                  inv=True, w=10, h=1).pack()


# ══════════════════════════════════════════════════════════════════
#  GAME SCREEN
# ══════════════════════════════════════════════════════════════════

class GameScreen(BaseScreen):
    CW = 500        # canvas width
    CH = 560        # canvas height
    FRAME_MS = 16   # ~60 fps

    MAGNET_FRAMES = 300     # ~5 seconds of pull
    MAGNET_PULL   = 0.08    # fraction of the gap closed per frame
    MAGNET_MAX_DX = 4.0     # px per frame, so the pull stays readable

    PAUSE_TAG = 'pause'
    _MOVE_KEYS = {'left': 'l', 'a': 'l', 'right': 'r', 'd': 'r'}

    def __init__(self, app, difficulty):
        super().__init__(app)
        self.difficulty  = difficulty
        self._base_speed = 1.8 if difficulty == 'easy' else 3.6
        self._spawn_ms   = 1900 if difficulty == 'easy' else 1100
        self.sm          = ScoreManager(difficulty)
        self.basket      = None
        self.objects     = []   # active FallingObject instances
        self.popups      = []   # active ScorePopup instances
        self.keys        = set()
        self.paused      = False
        self.running     = False
        self._loop_id    = None
        self._spawn_id   = None
        self._magnet     = 0

    # ── Build UI ──────────────────────────────────────────────────
    def build(self):
        t = self.tm.get()
        self.frame.configure(bg=t['bg'])

        # ── Top bar ──────────────────────────────────
        bar = tk.Frame(self.frame, bg=t['bg'])
        bar.pack(fill='x', padx=10, pady=(8, 4))

        self.score_lbl = self._lbl(bar, self._score_txt(), sz=12, bold=True)
        self.score_lbl.pack(side='left')

        self.lives_lbl = self._lbl(bar, self._lives_txt(), sz=12, bold=True)
        self.lives_lbl.pack(side='left', padx=14)

        self._lbl(bar, f"[{self.difficulty.upper()}]", sz=10, bold=True)\
            .pack(side='left')

        self.pause_btn = tk.Button(
            bar, text="⏸ PAUSE",
            font=("Courier", 10, "bold"),
            bg=t['btn_bg'], fg=t['btn_fg'],
            relief='flat', cursor='hand2',
            command=self.toggle_pause
        )
        self.pause_btn.pack(side='right')

        # ── Canvas ───────────────────────────────────
        self.cv = tk.Canvas(
            self.frame,
            width=self.CW, height=self.CH,
            bg=t['canvas_bg'],
            highlightthickness=2,
            highlightbackground=t['fg']
        )
        self.cv.pack()

        # ── Status + hint ────────────────────────────
        self.status_lbl = self._lbl(self.frame, "", sz=9, bold=True)
        self.status_lbl.pack(pady=(4, 0))

        best = self.app.save.best(self.difficulty)
        self._lbl(self.frame,
                  f"← → / A D  Gerak   |   P  Jeda   |   Rekor {best}",
                  sz=8).pack(pady=2)

        self._init_game()

    # ── Init game ─────────────────────────────────────────────────
    def _init_game(self):
        t = self.tm.get()
        self.basket = Basket(self.cv, self.CW // 2, self.CH - 65, t, self.CW)
        self.running = True
        self._bind_keys()
        self._schedule_spawn()
        self._loop()

    # ── Key bindings ──────────────────────────────────────────────
    # One press/release pair covers every key, so case and layout never
    # matter: <a> alone would leave the game dead with Caps Lock on.
    def _bind_keys(self):
        self.root.bind('<KeyPress>', lambda e: self._on_key(e, True))
        self.root.bind('<KeyRelease>', lambda e: self._on_key(e, False))
        # Losing focus mid-press swallows the KeyRelease, which would leave
        # the basket sliding into a wall for good.
        self.root.bind('<FocusOut>', lambda e: self.keys.clear())

    def _unbind_keys(self):
        for seq in ('<KeyPress>', '<KeyRelease>', '<FocusOut>'):
            try:
                self.root.unbind(seq)
            except tk.TclError:
                pass

    def _on_key(self, event, pressed):
        key = (event.keysym or '').lower()
        direction = self._MOVE_KEYS.get(key)
        if direction:
            self.keys.add(direction) if pressed else self.keys.discard(direction)
        elif pressed and key == 'p':
            self.toggle_pause()

    def _cancel_afters(self):
        for aid in (self._loop_id, self._spawn_id):
            if aid is not None:
                try:
                    self.root.after_cancel(aid)
                except (tk.TclError, ValueError):
                    pass
        self._loop_id = self._spawn_id = None

    def hide(self):
        self.running = False
        self._unbind_keys()
        self._cancel_afters()
        super().hide()

    # ── HUD helpers ───────────────────────────────────────────────
    def _score_txt(self):
        return f"SKOR: {self.sm.score}/{ScoreManager.TARGET}"

    def _lives_txt(self):
        return "♥ " * self.sm.lives

    def _status_txt(self):
        parts = []
        if self.sm.multiplier > 1:
            parts.append(f"COMBO x{self.sm.multiplier}")
        if self._magnet > 0:
            parts.append(f"MAGNET {self._magnet * self.FRAME_MS / 1000:.1f}s")
        return "   ".join(parts)

    def _update_hud(self):
        self.score_lbl.config(text=self._score_txt())
        self.lives_lbl.config(text=self._lives_txt())
        self.status_lbl.config(text=self._status_txt())

    # ── Spawn logic ───────────────────────────────────────────────
    def _schedule_spawn(self):
        if not self.running:
            return
        self._spawn_id = self.root.after(self._spawn_ms, self._spawn)

    def _spawn(self):
        self._spawn_id = None
        if not self.running:
            return
        if not self.paused:
            classes, weights = spawn_weights(self.sm.score)
            cls = random.choices(classes, weights=weights)[0]
            x = random.randint(55, self.CW - 55)
            self.objects.append(cls(self.cv, x, -65, self.tm.get()))
        self._schedule_spawn()

    # ── Main game loop (~60 fps) ──────────────────────────────────
    def _loop(self):
        self._loop_id = None
        if not self.running:
            return

        if not self.paused:
            # Basket movement
            if 'l' in self.keys:
                self.basket.move_left()
            if 'r' in self.keys:
                self.basket.move_right()

            # Objects movement + collision
            self._process_objects()

            # Animate score popups
            for p in self.popups[:]:
                p.tick()
                if p.dead:
                    p.delete()
                    self.popups.remove(p)

            # Refresh HUD
            self._update_hud()

            # End conditions
            if self.sm.game_over:
                self._show_end(won=False)
                return
            if self.sm.win:
                self._show_end(won=True)
                return

        self._loop_id = self.root.after(self.FRAME_MS, self._loop)

    def _process_objects(self):
        speed = fall_speed(self._base_speed, self.sm.score)
        mouth = self.basket.mouth_rect()

        if self._magnet > 0:
            self._magnet -= 1

        for obj in self.objects[:]:
            dx = 0.0
            if self._magnet > 0:
                pull = (self.basket.x - obj.x) * self.MAGNET_PULL
                dx = max(-self.MAGNET_MAX_DX, min(self.MAGNET_MAX_DX, pull))
            obj.move(dx, speed)

            # Fell off bottom: only a useful item breaks the combo
            if obj.y > self.CH:
                if obj.is_good():
                    self.sm.miss()
                obj.delete()
                self.objects.remove(obj)
                continue

            # Collision uses the object's real width, not just its center
            if rects_overlap(obj.rect, mouth):
                self._catch(obj)
                obj.delete()
                self.objects.remove(obj)

    def _catch(self, obj):
        """Handle an object landing in the basket."""
        if obj.powerup == 'magnet':
            self._magnet = self.MAGNET_FRAMES
            sound.play('powerup')
            self._popup(obj, "MAGNET!", size=12)
            return

        before = self.sm.multiplier
        gained = self.sm.catch(obj.score_value, obj.life_delta)

        text = f"+{gained}" if gained > 0 else str(gained)
        if obj.life_delta > 0:
            text += " +♥"
        elif obj.life_delta < 0:
            text += " " + "-♥" * -obj.life_delta

        if obj.life_delta < 0:
            sound.play('bad')
        elif obj.life_delta > 0:
            sound.play('life')
        elif self.sm.multiplier > before:
            sound.play('combo')
        else:
            sound.play('catch')

        self._popup(obj, text)

    def _popup(self, obj, text, size=14):
        self.popups.append(
            ScorePopup(self.cv, obj.center_x, self.basket.y - 18,
                       text, self.tm.get(), size=size)
        )

    # ── Pause / Resume ────────────────────────────────────────────
    def toggle_pause(self):
        if not self.running:
            return
        self.paused = not self.paused
        self.keys.clear()   # a key held across the pause must not carry over
        t = self.tm.get()

        if self.paused:
            self.pause_btn.config(text="▶ RESUME")
            cx, cy = self.CW // 2, self.CH // 2
            self.cv.create_rectangle(
                cx-148, cy-78, cx+148, cy+78,
                fill=t['canvas_bg'], outline=t['fg'], width=3,
                tags=self.PAUSE_TAG
            )
            self.cv.create_text(
                cx, cy,
                text="⏸  JEDA\n\n[P] untuk melanjutkan",
                font=("Courier", 18, "bold"),
                fill=t['fg'], justify='center',
                tags=self.PAUSE_TAG
            )
        else:
            self.pause_btn.config(text="⏸ PAUSE")
            self.cv.delete(self.PAUSE_TAG)

    # ── End game overlay ──────────────────────────────────────────
    def _show_end(self, won):
        self.running = False
        self._unbind_keys()
        self._cancel_afters()

        is_record = self.app.save.submit(self.difficulty, self.sm.score)
        best = self.app.save.best(self.difficulty)
        sound.play('win' if won else 'lose')

        t = self.tm.get()
        cx, cy = self.CW // 2, self.CH // 2

        # Panel background
        self.cv.create_rectangle(
            cx-215, cy-175, cx+215, cy+175,
            fill=t['canvas_bg'], outline=t['fg'], width=3
        )

        def line(dy, text, size, bold=True):
            self.cv.create_text(
                cx, cy + dy, text=text,
                font=("Courier", size, "bold" if bold else "normal"),
                fill=t['fg']
            )

        line(-128, "★  KAMU MENANG!  ★" if won else "✕  GAME OVER  ✕", 18)
        line(-92, f"Skor Akhir : {self.sm.score}/{ScoreManager.TARGET}", 13, False)
        line(-66, f"Difficulty : {self.difficulty.upper()}", 12, False)
        line(-42, "★ REKOR BARU! ★" if is_record else f"Rekor : {best}", 11)

        self.cv.create_line(cx-165, cy-22, cx+165, cy-22, fill=t['fg'], width=1)

        # Scoreboard reminder, generated from the classes themselves
        goods = "  ".join(f"{c.name} {c.label()}"
                          for c in ALL_CLASSES if c.score_value > 0)
        bads = "  ".join(f"{c.name} {c.label()}"
                         for c in ALL_CLASSES if c.score_value < 0)
        line(-4, goods, 8, False)
        line(14, bads, 8, False)

        # Action buttons (embedded in canvas via create_window)
        for lbl, cmd, oy in [
            ("↺  MAIN LAGI",
             lambda: self.root.after(0, lambda: self.app.start_game(self.difficulty)),
             56),
            ("⌂  MENU UTAMA",
             lambda: self.root.after(0, self.app.show_main_menu),
             108),
        ]:
            btn = tk.Button(
                self.cv, text=lbl,
                font=("Courier", 11, "bold"),
                bg=t['btn_bg'], fg=t['btn_fg'],
                relief='flat', cursor='hand2',
                command=cmd
            )
            self.cv.create_window(cx, cy + oy,
                                  window=btn, width=195, height=40)
