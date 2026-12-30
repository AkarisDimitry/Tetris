"""Pygame window and keyboard controls."""

import argparse
import os

import pygame

from .engine import StackGame
from .render import SIZE, Renderer


def main(argv=None):
    parser = argparse.ArgumentParser(description="Pastel Stack Lab falling-shape puzzle.")
    parser.add_argument("--seed", type=int)
    parser.add_argument("--width", type=int, default=12)
    parser.add_argument("--height", type=int, default=18)
    parser.add_argument("--frames", type=int, help="Run a finite number of display frames")
    parser.add_argument("--headless", action="store_true")
    parser.add_argument("--screenshot")
    args = parser.parse_args(argv)
    if args.headless:
        os.environ.setdefault("SDL_VIDEODRIVER", "dummy")
        os.environ.setdefault("SDL_AUDIODRIVER", "dummy")
    try:
        game = StackGame(args.width, args.height, args.seed)
    except ValueError as error:
        parser.error(str(error))
    if args.frames is not None and args.frames < 1:
        parser.error("--frames must be positive")
    pygame.init()
    window = pygame.display.set_mode(SIZE)
    pygame.display.set_caption("Pastel Stack Lab")
    clock = pygame.time.Clock()
    renderer = Renderer()
    running, paused, frame_count = True, False, 0
    held = {}
    moves = {pygame.K_LEFT: (-1, 0), pygame.K_RIGHT: (1, 0), pygame.K_DOWN: (0, 1)}
    try:
        while running and (args.frames is None or frame_count < args.frames):
            dt = min(clock.tick(60) / 1000, 0.1)
            for event in pygame.event.get():
                if event.type == pygame.QUIT:
                    running = False
                elif event.type == pygame.KEYUP:
                    held.pop(event.key, None)
                elif event.type == pygame.WINDOWFOCUSLOST:
                    held.clear()
                elif event.type == pygame.KEYDOWN:
                    key = event.key
                    if key == pygame.K_ESCAPE:
                        running = False
                    elif key == pygame.K_r:
                        game = StackGame(args.width, args.height, args.seed)
                        paused = False
                        held.clear()
                    elif key == pygame.K_p:
                        paused = not paused
                        held.clear()
                    elif not paused and not game.game_over:
                        if key in moves and key not in held:
                            game.move(*moves[key])
                            held[key] = 0.15
                        elif key in (pygame.K_z, pygame.K_UP):
                            game.rotate(-1)
                        elif key == pygame.K_x:
                            game.rotate(1)
                        elif key == pygame.K_SPACE:
                            game.hard_drop()
                        elif key in (pygame.K_LSHIFT, pygame.K_RSHIFT):
                            game.hold()
            if not paused and not game.game_over:
                for key in list(held):
                    held[key] -= dt
                    if held[key] <= 0:
                        game.move(*moves[key])
                        held[key] += 0.055
                game.update(dt)
            renderer.draw(window, game, paused=paused)
            pygame.display.flip()
            frame_count += 1
        if args.screenshot:
            pygame.image.save(window, args.screenshot)
    finally:
        pygame.quit()
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
