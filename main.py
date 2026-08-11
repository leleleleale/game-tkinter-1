"""Catch Falling Objects - Pixel Edition. Entry point.

Run with:  python main.py
"""

from __future__ import annotations

import tkinter as tk
from pathlib import Path

import sound
from game_logic import SaveData, ThemeManager
from screens import (BaseScreen, DifficultyScreen, GameScreen,
                     MainMenuScreen, SettingsScreen)

SAVE_PATH = Path(__file__).resolve().parent / 'savedata.json'


class App:
    """Root controller: owns the window, the save file and screen switching."""

    def __init__(self):
        self.root = tk.Tk()
        self.root.title("Catch Falling Objects")
        self.root.geometry("520x740")
        self.root.resizable(False, False)

        self.save = SaveData(SAVE_PATH)
        self.theme_manager = ThemeManager(self.save.get('theme', 'light'))
        sound.enabled = bool(self.save.get('sound', True))

        self._screen: BaseScreen | None = None

        self.root.protocol("WM_DELETE_WINDOW", self.quit)
        self.show_main_menu()
        self.root.mainloop()

    # ── Screen switching ──────────────────────────────────────────
    def _switch(self, screen: BaseScreen):
        if self._screen:
            self._screen.hide()
        self._screen = screen
        self._screen.show()
        self.root.configure(bg=self.theme_manager.get()['bg'])

    # ── Public navigation methods ─────────────────────────────────
    def show_main_menu(self):
        self._switch(MainMenuScreen(self))

    def show_difficulty(self):
        self._switch(DifficultyScreen(self))

    def show_settings(self):
        self._switch(SettingsScreen(self))

    def start_game(self, difficulty: str):
        self._switch(GameScreen(self, difficulty))

    # ── Settings ──────────────────────────────────────────────────
    def toggle_theme(self):
        self.save.set('theme', self.theme_manager.toggle())
        self.show_settings()

    def toggle_sound(self):
        sound.enabled = not sound.enabled
        self.save.set('sound', sound.enabled)
        sound.play('catch')
        self.show_settings()

    # ── Safe close ────────────────────────────────────────────────
    def quit(self):
        if self._screen:
            self._screen.hide()
        self.root.destroy()


if __name__ == '__main__':
    App()
