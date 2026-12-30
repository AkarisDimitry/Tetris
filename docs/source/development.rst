Development
===========

Verification
------------

.. code-block:: bash

   pip install -e ".[dev,docs,examples]"
   SDL_VIDEODRIVER=dummy SDL_AUDIODRIVER=dummy pytest
   ruff check src tests examples main.py
   pastel-stack --headless --frames 2 --screenshot /tmp/frame.png
   sphinx-build -W -b html docs/source docs/_build/html

Tests check seeded bags, reserve and spawn state, unsuccessful moves, rotation, the landing projection, simultaneous row clearing, score, game-over behavior, gravity, heuristic gameplay and real off-screen rendering. No external visual or audio assets are required.
