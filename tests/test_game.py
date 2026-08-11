"""Headless checks for the game rules. Run with:  python tests/test_game.py

No framework on purpose: plain asserts, one file, exits non-zero on failure.
"""

import sys
import tempfile
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from game_logic import SaveData, ScoreManager, fall_speed, rects_overlap
from game_objects import (ALL_CLASSES, Bomb, Heart, Pencil, Trash,
                          spawn_weights)


def test_combo_multiplies_only_gains():
    sm = ScoreManager('hard')
    assert sm.multiplier == 1
    for _ in range(3):
        sm.catch(10)
    assert sm.score == 30
    assert sm.multiplier == 2          # 3 clean catches = one step up
    sm.catch(10)
    assert sm.score == 50              # 10 x2

    sm.catch(Trash.score_value, Trash.life_delta)
    assert sm.score == 30              # penalty is never multiplied
    assert sm.lives == 2
    assert sm.multiplier == 1          # combo broken


def test_miss_breaks_combo_but_costs_nothing():
    sm = ScoreManager('easy')
    for _ in range(3):
        sm.catch(10)
    assert sm.multiplier == 2
    sm.miss()
    assert sm.multiplier == 1
    assert sm.lives == 5 and sm.score == 30


def test_score_floor_and_life_cap():
    sm = ScoreManager('easy')
    assert sm.lives == 5
    sm.catch(Heart.score_value, Heart.life_delta)
    assert sm.lives == 5               # capped, no free stockpiling
    for _ in range(2):
        sm.catch(Bomb.score_value, Bomb.life_delta)
    assert sm.score == 0               # clamped, never negative
    assert sm.lives == 1
    assert not sm.game_over
    sm.catch(Trash.score_value, Trash.life_delta)
    assert sm.game_over


def test_speed_ramp_is_capped():
    assert fall_speed(2.0, 0) == 2.0
    assert fall_speed(2.0, 180) == 3.0
    assert fall_speed(2.0, 10_000) == 4.0


def test_wide_object_grazing_the_basket_counts():
    basket_mouth = (200, 500, 272, 516)
    ruler_left_edge_only = (150, 502, 206, 518)      # center is off-basket
    assert rects_overlap(ruler_left_edge_only, basket_mouth)
    assert not rects_overlap((100, 502, 150, 518), basket_mouth)   # too far left
    assert not rects_overlap((210, 400, 240, 460), basket_mouth)   # still falling


def test_badge_text_tracks_score_value():
    assert Pencil.label() == f"+{Pencil.score_value}"
    assert Trash.label() == str(Trash.score_value)
    assert Heart.is_good() and not Trash.is_good() and not Bomb.is_good()


def test_bombs_only_appear_later():
    classes, early = spawn_weights(0)
    _, late = spawn_weights(400)
    i = classes.index(Bomb)
    assert early[i] == 0 and late[i] > 0
    assert min(early) >= 0 and sum(early) > 0
    assert len(classes) == len(ALL_CLASSES)


def test_savedata_survives_a_corrupt_file():
    with tempfile.TemporaryDirectory() as d:
        path = Path(d) / 'savedata.json'
        save = SaveData(path)
        assert save.best('easy') == 0
        assert save.submit('easy', 120) is True
        assert save.submit('easy', 90) is False
        assert SaveData(path).best('easy') == 120      # survives a restart

        path.write_text('{ not json', encoding='utf-8')
        assert SaveData(path).best('easy') == 0        # no crash


if __name__ == '__main__':
    tests = [v for k, v in sorted(globals().items()) if k.startswith('test_')]
    for fn in tests:
        fn()
        print(f"ok   {fn.__name__}")
    print(f"\n{len(tests)} passed")
