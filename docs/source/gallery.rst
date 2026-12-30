Examples and gallery
====================

Recorded gameplay
-----------------

.. figure:: ../../examples/results/stack_lab.gif
   :alt: Actual pastel stack gameplay with falling shapes, clearing rows and live statistics
   :width: 100%

   The demonstration uses the engine's heuristic player to search reachable translations and rotations, evaluate legal landings and apply the selected moves. Frames are captured from the same Pygame renderer used in the interactive application. Seed 31 places 30 shapes, clears 9 rows and reaches a score of 1,156.

.. code-block:: bash

   pip install -e ".[examples]"
   python examples/render_gallery.py

The accompanying demo.json contains the actual final simulation statistics.
