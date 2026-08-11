# Catch Falling Object - Pixel Edition

Final Project for Object-Oriented Programming Course.

## Description
Catch Falling Object is a 2D arcade game built with Python and Tkinter. Players
catch useful school items with a basket while avoiding hazards, racing to a
target score of 450 before running out of lives. All artwork is drawn at runtime
with canvas primitives, so the project ships without a single image asset.

## Features
- Easy and Hard difficulty modes
- Dark and Light themes, remembered between sessions
- Score, lives, and a combo multiplier that rewards clean streaks
- Fall speed that ramps with your score, capped at twice the base
- Spawn table that shifts with progress: fewer freebies, more hazards
- Magnet power-up that pulls falling items toward the basket
- Per-difficulty high scores saved to `savedata.json`
- Sound effects through the standard library (Windows), toggleable in Settings
- Pause and Resume
- Width-aware collision detection

## Controls
| Key | Action |
| --- | --- |
| `A` / `←` | Move left |
| `D` / `→` | Move right |
| `P` | Pause / Resume |

Key handling is case-insensitive, so Caps Lock does not break the controls.

## Objects
| Object | Score | Lives | Notes |
| --- | --- | --- | --- |
| Pensil | +10 | — | Common |
| Penghapus | +17 | — | Common |
| Penggaris | +23 | — | Wide, easy to catch |
| Buku | +25 | — | Best regular item |
| Nyawa | +5 | +1 | Capped at 5 lives |
| Magnet | 0 | — | ~5 s of pull toward the basket |
| Sampah | -20 | -1 | Breaks the combo |
| Bom | -40 | -2 | Only appears once the score climbs |

Positive scores are multiplied by the combo, penalties never are — a long streak
can never make catching trash profitable.

## Requirements
- Python 3.9 or newer
- Tkinter (bundled with the official Python installer; on Debian/Ubuntu install
  `python3-tk`)

No third-party packages. See `requirements.txt`.

## How to Run

```bash
python main.py
```

## Tests

Game rules live in `game_logic.py`, which imports no GUI code, so they can be
checked without opening a window:

```bash
python tests/test_game.py
```

## Project Structure
| File | Responsibility |
| --- | --- |
| `main.py` | `App` root controller, window setup, screen switching, entry point |
| `screens.py` | `BaseScreen` and the menu, difficulty, settings, and game screens |
| `game_objects.py` | `FallingObject` hierarchy, `Basket`, `ScorePopup`, spawn table |
| `game_logic.py` | `ScoreManager`, `ThemeManager`, `SaveData`, pure rule helpers |
| `sound.py` | Standard-library beeps, a no-op on platforms without `winsound` |
| `tests/test_game.py` | Headless assertions over the game rules |
| `demo.py` | The original single-file version, kept for reference |

## OOP Concepts Used
- Class and object
- Inheritance: eight falling items specialise one `FallingObject` base
- Polymorphism: each subclass supplies its own `_draw()`, the game loop treats
  them all identically
- Encapsulation: score, theme, and save state each hide behind a small API
- Composition: `App` owns screens, a screen owns the basket and its objects
- Class attributes as data: stats and the spawn table drive behaviour, so the
  score badge painted on an item is generated from `score_value` and cannot
  disagree with it

## Author
Al Hafez Yusufu Heriyawan
