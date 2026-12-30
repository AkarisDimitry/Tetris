User guide
==========

Install and play
----------------

.. code-block:: bash

   pip install git+https://github.com/AkarisDimitry/Tetris.git
   pastel-stack --seed 31

The default laboratory board has 12 columns and 18 rows. Use --width and --height to choose a different board size. A numeric seed repeats the piece-bag sequence.

Controls
--------

* Left and right: move.
* Down: move one row down, with held-key repeat.
* Z or Up: rotate counter-clockwise.
* X: rotate clockwise.
* Space: drop to the lowest valid location and lock.
* Shift: reserve or swap once per placement.
* P: pause; R: restart; Escape: exit.

The dashboard shows the score, rows, level, upcoming pieces, reserve, distribution and recent row-clearing history. The original supplied cell geometries are used with configurable board dimensions, a distinct pastel interface and symmetric rotation kicks.
