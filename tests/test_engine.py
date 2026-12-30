from dataclasses import replace

from pastel_stack import SHAPES, Piece, StackGame
from pastel_stack.autoplay import apply_action, plan_placement


def test_seeded_bag_and_hold():
    a, b = StackGame(seed=5), StackGame(seed=5)
    assert a.current == b.current
    assert a.preview == b.preview
    original = a.current.kind
    queued = a.preview[0]
    assert a.hold()
    assert a.hold_kind == original and a.current.kind == queued
    assert not a.hold()
    a.hard_drop()
    assert a.hold()
    assert a.current.kind == original


def test_position_rotation_and_ghost():
    game = StackGame(seed=8)
    original = game.current
    assert not game.move(columns=-20)
    assert game.current == original
    assert game.rotate()
    assert game.valid(game.current)
    bottom = game.landing()
    assert game.valid(bottom)
    assert not game.valid(replace(bottom, row=bottom.row + 1))
    assert game.current != bottom


def test_clear_multiple_rows_and_scoring():
    game = StackGame(width=6, height=8, seed=4)
    for row in (-1, -2):
        game.board[row] = ["I", "I", None, None, "I", "I"]
    game.current = Piece("O", 0, 2)
    assert game.hard_drop() == 2
    assert game.lines == 2 and game.pieces_locked == 1
    assert all(cell is None for row in game.board for cell in row)
    assert game.score > 0 and game.clear_counts[2] == 1


def test_top_collision_game_over():
    game = StackGame(seed=5)
    game.board[0] = ["I"] * game.width
    game._spawn("O")
    assert game.game_over and not game.move(rows=1)


def test_autoplay_and_gravity():
    game = StackGame(seed=17)
    initial = game.current.row
    game.update(game.gravity_interval + 0.01)
    assert game.current.row == initial + 1
    for _ in range(45):
        if game.game_over:
            break
        for action in plan_placement(game):
            assert apply_action(game, action)
        game.hard_drop()
    assert game.pieces_locked >= 30
    assert game.lines > 0
    assert sum(game.counts.values()) == game.pieces_locked
    assert all(cell is None or cell in SHAPES for row in game.board for cell in row)


def test_headless_renderer(tmp_path, monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    from pastel_stack.app import main

    screenshot = tmp_path / "frame.png"
    assert (
        main(["--headless", "--frames", "2", "--seed", "17", "--screenshot", str(screenshot)]) == 0
    )
    assert screenshot.stat().st_size > 1000
