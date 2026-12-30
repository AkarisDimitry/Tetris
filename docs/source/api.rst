API reference
=============

Game model
----------

.. automodule:: pastel_stack.engine
   :members: Piece, StackGame

.. automodule:: pastel_stack.autoplay
   :members: plan_placement, apply_action

The pure model uses a seeded shuffled bag, actual occupied cells and validated translations. Locking compacts all completed rows in a single operation, updates score and statistics, then spawns the next piece. The score awards ten points per placement, hard-drop travel, quadratic row-clear bonuses and a streak bonus.

Rendering
---------

The Pygame Renderer draws a supplied game state to a display or off-screen surface. The application uses capped frame time and separate held-key timing.
