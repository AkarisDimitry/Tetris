"""Small heuristic player for reproducible demonstrations."""

from collections import deque
from dataclasses import replace

from .engine import StackGame


def _score(board, cleared):
    heights, holes = [], 0
    for column in range(len(board[0])):
        occupied = [row for row in range(len(board)) if board[row][column] is not None]
        height = len(board) - occupied[0] if occupied else 0
        heights.append(height)
        holes += height - len(occupied)
    roughness = sum(abs(a - b) for a, b in zip(heights, heights[1:]))
    return 12 * cleared - 4.5 * holes - 0.65 * sum(heights) - 0.8 * roughness - max(heights)


def plan_placement(game: StackGame):
    """Search reachable horizontal moves and rotations, then score legal landings."""
    original = game.current
    queue = deque([(original, ())])
    visited = {original}
    best_actions, best_score = (), float("-inf")
    while queue:
        piece, actions = queue.popleft()
        landing = game.landing(piece)
        board = [row.copy() for row in game.board]
        for row, column in landing.cells:
            board[row][column] = landing.kind
        compacted, cleared = game.clear_rows(board)
        score = _score(compacted, cleared)
        if score > best_score:
            best_actions, best_score = actions, score
        neighbors = [
            (replace(piece, column=piece.column - 1), "left"),
            (replace(piece, column=piece.column + 1), "right"),
            (game.rotated(piece, 1), "clockwise"),
            (game.rotated(piece, -1), "counterclockwise"),
        ]
        for candidate, action in neighbors:
            if candidate is not None and candidate not in visited and game.valid(candidate):
                visited.add(candidate)
                queue.append((candidate, (*actions, action)))
    return best_actions


def apply_action(game, action):
    if action == "left":
        return game.move(columns=-1)
    if action == "right":
        return game.move(columns=1)
    return game.rotate(1 if action == "clockwise" else -1)
