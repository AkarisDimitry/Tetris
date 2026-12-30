"""Deterministic falling-shape puzzle rules, independent of Pygame."""

import random
from collections import Counter, deque
from dataclasses import dataclass, replace
from math import isfinite

# Cell geometry retained from the author's original project.
SHAPES = {
    "I": ((0, 0), (0, 1), (0, 2), (0, 3)),
    "O": ((0, 0), (0, 1), (1, 0), (1, 1)),
    "T": ((0, 0), (0, 1), (0, 2), (1, 1)),
    "S": ((0, 1), (0, 2), (1, 0), (1, 1)),
    "Z": ((0, 0), (0, 1), (1, 1), (1, 2)),
    "J": ((0, 0), (0, 1), (0, 2), (1, 2)),
    "L": ((0, 0), (0, 1), (0, 2), (1, 0)),
}

COLORS = {
    "I": "#a9d6f5",
    "O": "#f2e1a4",
    "T": "#c7b9f3",
    "S": "#a8e7d1",
    "Z": "#f8b3d1",
    "J": "#91b4df",
    "L": "#ffc7ad",
}


def _rotate(cells):
    height = max(row for row, _ in cells)
    return tuple(sorted((column, height - row) for row, column in cells))


def _orientations(cells):
    result = [tuple(sorted(cells))]
    for _ in range(3):
        result.append(_rotate(result[-1]))
    return tuple(result)


ROTATIONS = {name: _orientations(cells) for name, cells in SHAPES.items()}
KICKS = ((0, 0), (0, -1), (0, 1), (0, -2), (0, 2), (-1, 0), (-1, -1), (-1, 1), (-2, 0))


@dataclass(frozen=True)
class Piece:
    kind: str
    row: int
    column: int
    rotation: int = 0

    @property
    def cells(self):
        return tuple(
            (self.row + row, self.column + column)
            for row, column in ROTATIONS[self.kind][self.rotation % 4]
        )


class StackGame:
    """A configurable falling-shape game with seeded bags and reproducible state."""

    def __init__(self, width=12, height=18, seed=None):
        if not 6 <= width <= 24 or not 8 <= height <= 30:
            raise ValueError("Board dimensions must be 6–24 columns and 8–30 rows")
        self.width, self.height = width, height
        self.seed = seed
        self.rng = random.Random(seed)
        self.board = [[None] * width for _ in range(height)]
        self.bag = []
        self.queue = deque()
        self.hold_kind = None
        self.hold_used = False
        self.game_over = False
        self.score = 0
        self.lines = 0
        self.pieces_locked = 0
        self.streak = 0
        self.best_streak = 0
        self.counts = Counter()
        self.clear_counts = Counter()
        self.history = deque(maxlen=32)
        self.elapsed = 0.0
        self.gravity_elapsed = 0.0
        self.clear_flash = 0.0
        self.last_clear = 0
        self._fill_queue()
        self._spawn()

    @property
    def level(self):
        return 1 + self.lines // 6

    @property
    def gravity_interval(self):
        return max(0.08, 0.65 * 0.85 ** (self.level - 1))

    @property
    def preview(self):
        return tuple(self.queue)

    def _fill_queue(self):
        while len(self.queue) < 3:
            if not self.bag:
                self.bag = list(SHAPES)
                self.rng.shuffle(self.bag)
            self.queue.append(self.bag.pop())

    def _spawn(self, kind=None, reset_hold=True):
        if kind is None:
            kind = self.queue.popleft()
            self._fill_queue()
        width = max(column for _, column in SHAPES[kind]) + 1
        self.current = Piece(kind, 0, (self.width - width) // 2)
        self.gravity_elapsed = 0.0
        if reset_hold:
            self.hold_used = False
        if not self.valid(self.current):
            self.game_over = True

    def valid(self, piece):
        """Return whether all occupied cells lie within the unoccupied board."""
        return all(
            0 <= r < self.height and 0 <= c < self.width and self.board[r][c] is None
            for r, c in piece.cells
        )

    def move(self, columns=0, rows=0):
        """Attempt a translation, retaining the original state on failure."""
        if self.game_over:
            return False
        candidate = replace(
            self.current, row=self.current.row + rows, column=self.current.column + columns
        )
        if not self.valid(candidate):
            return False
        self.current = candidate
        return True

    def rotated(self, piece, direction=1):
        """Return a valid rotation with simple symmetric wall/floor kicks."""
        if direction not in (-1, 1):
            raise ValueError("Rotation direction must be -1 or 1")
        rotation = (piece.rotation + direction) % 4
        for dr, dc in KICKS:
            candidate = Piece(piece.kind, piece.row + dr, piece.column + dc, rotation)
            if self.valid(candidate):
                return candidate
        return None

    def rotate(self, direction=1):
        if self.game_over:
            return False
        candidate = self.rotated(self.current, direction)
        if candidate is None:
            return False
        self.current = candidate
        return True

    def landing(self, piece=None):
        """Calculate the lowest reachable position without mutating the game."""
        piece = self.current if piece is None else piece
        while self.valid(replace(piece, row=piece.row + 1)):
            piece = replace(piece, row=piece.row + 1)
        return piece

    def hold(self):
        """Reserve or swap a piece once per placement."""
        if self.hold_used or self.game_over:
            return False
        reserved = self.hold_kind
        self.hold_kind = self.current.kind
        self._spawn(reserved, reset_hold=False)
        self.hold_used = True
        return True

    @staticmethod
    def clear_rows(board):
        """Return a fresh compacted board and the number of completed horizontal rows."""
        if not board or not board[0] or any(len(row) != len(board[0]) for row in board):
            raise ValueError("Expected a non-empty rectangular board")
        remaining = [row.copy() for row in board if any(cell is None for cell in row)]
        cleared = len(board) - len(remaining)
        return [[None] * len(board[0]) for _ in range(cleared)] + remaining, cleared

    def lock(self):
        """Place the current piece, clear rows, score, and spawn the following piece."""
        if self.game_over or not self.valid(self.current):
            return 0
        for row, column in self.current.cells:
            self.board[row][column] = self.current.kind
        self.board, cleared = self.clear_rows(self.board)
        self.pieces_locked += 1
        self.counts[self.current.kind] += 1
        self.last_clear = cleared
        self.history.append(cleared)
        self.lines += cleared
        self.streak = self.streak + 1 if cleared else 0
        self.best_streak = max(self.best_streak, self.streak)
        if cleared:
            self.clear_counts[cleared] += 1
            self.clear_flash = 0.45
        self.score += 10 + 40 * cleared * cleared + 12 * self.streak
        self._spawn()
        return cleared

    def hard_drop(self):
        """Move immediately to the landing position and lock the piece."""
        if self.game_over:
            return 0
        previous = self.current.row
        self.current = self.landing()
        self.score += self.current.row - previous
        return self.lock()

    def update(self, seconds):
        """Advance simulation time and apply gravity in deterministic intervals."""
        if not isfinite(seconds) or seconds < 0:
            raise ValueError("seconds must be finite and non-negative")
        if self.game_over:
            return
        self.elapsed += seconds
        self.clear_flash = max(0.0, self.clear_flash - seconds)
        self.gravity_elapsed += seconds
        while self.gravity_elapsed >= self.gravity_interval and not self.game_over:
            self.gravity_elapsed -= self.gravity_interval
            if not self.move(rows=1):
                remainder = self.gravity_elapsed
                self.lock()
                self.gravity_elapsed = remainder
