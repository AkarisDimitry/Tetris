"""Render deterministic gameplay using the same actual Pygame interface."""

import json
import os
from pathlib import Path

os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
os.environ.setdefault("SDL_AUDIODRIVER", "dummy")

import pygame
from PIL import Image

from pastel_stack import StackGame
from pastel_stack.autoplay import apply_action, plan_placement
from pastel_stack.render import SIZE, Renderer


def main():
    output = Path(__file__).resolve().parent / "results"
    output.mkdir(exist_ok=True)
    pygame.init()
    renderer = Renderer()
    surface = pygame.Surface(SIZE)
    game = StackGame(seed=31)
    frames = []

    def capture():
        renderer.draw(surface, game, demo=True)
        frames.append(Image.frombytes("RGB", SIZE, pygame.image.tostring(surface, "RGB")))

    try:
        for turn in range(30):
            if game.game_over:
                break
            for action in plan_placement(game):
                if not apply_action(game, action):
                    raise RuntimeError("The heuristic selected an unreachable position")
            if turn < 27:
                capture()
            destination = game.landing().row
            halfway = (game.current.row + destination) // 2
            while game.current.row < halfway:
                game.move(rows=1)
            capture()
            game.hard_drop()
            capture()
            game.clear_flash = max(0, game.clear_flash - 0.16)
        frames[-2].save(output / "stack_lab.png", optimize=True)
        frames[0].save(
            output / "stack_lab.gif",
            save_all=True,
            append_images=frames[1:],
            duration=85,
            loop=0,
            optimize=True,
        )
        summary = {
            "seed": 31,
            "width": game.width,
            "height": game.height,
            "pieces_locked": game.pieces_locked,
            "rows_cleared": game.lines,
            "score": game.score,
            "best_streak": game.best_streak,
            "piece_counts": dict(game.counts),
            "clear_counts": dict(game.clear_counts),
        }
        (output / "demo.json").write_text(json.dumps(summary, indent=2) + "\n")
        print(summary)
    finally:
        pygame.quit()


if __name__ == "__main__":
    main()
