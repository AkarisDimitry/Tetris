# Pastel Stack Lab

A distinctive pastel falling-shape puzzle developed from the original project in this repository. The game separates a deterministic Python engine, an interactive Pygame dashboard, and a reproducible heuristic gameplay demonstration.

[Documentation](https://akarisdimitry.github.io/Tetris/) · [Animated gameplay](https://akarisdimitry.github.io/Tetris/gallery.html)

![Recorded gameplay from the actual renderer](examples/results/stack_lab.gif)

## Installation and play

```bash
pip install git+https://github.com/AkarisDimitry/Tetris.git
pastel-stack --seed 31
```

From the checkout, run `python main.py`. The default board is 12 × 18. Customize it using `--width` and `--height`.

| Key | Action |
| --- | --- |
| Left / Right | Move horizontally |
| Down | Descend |
| Z / Up, X | Rotate counter-clockwise / clockwise |
| Space | Drop and place |
| Shift | Reserve or exchange a shape |
| P | Pause or continue |
| R | Restart |
| Escape | Exit |

The interface contains the live board, landing outline, score, rows, level, upcoming shapes, reserve, shape distribution and recent row clears. State changes reset correctly on spawn and reserve.

## Python API

```python
from pastel_stack import StackGame

game = StackGame(width=12, height=18, seed=17)
game.move(columns=-1)
game.rotate()
landing = game.landing()
game.hard_drop()
print(game.score, game.lines, game.preview)
```

The author's original piece geometries are retained. The game uses a configurable board, simple symmetric kicks, and its own scoring rule based on placements, drop distance, completed rows and consecutive clear streaks. The graphics use original geometric elements drawn by Pygame.

## Reproducible example

![Static gameplay dashboard](examples/results/stack_lab.png)

The heuristic demonstration searches reachable moves and legal landings. With seed 31 it placed 30 shapes, cleared 9 rows and reached 1,156 points. The animation is recorded directly from the renderer and the final statistics are available in `examples/results/demo.json`.

```bash
pip install -e ".[dev,docs,examples]"
python examples/render_gallery.py
SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy pytest
ruff check src tests examples main.py
sphinx-build -W -b html docs/source docs/_build/html
```

A finite, headless rendering check is available with `pastel-stack --headless --frames 2 --screenshot frame.png`.
