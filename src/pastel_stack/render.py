"""A distinctive pastel dashboard for the original falling-shape project."""

import pygame

from .engine import COLORS, SHAPES

BACKGROUND = "#1c293a"
PANEL = "#29384f"
BOARD = "#152234"
TEXT = "#edf1ff"
MUTED = "#a9bdd8"
MINT = "#a8e7d1"
PINK = "#f8b3d1"
LAVENDER = "#c7b9f3"
SIZE = (1040, 750)


class Renderer:
    """Draw the game to a display or an off-screen Pygame surface."""

    def __init__(self):
        if not pygame.font.get_init():
            pygame.font.init()
        self.title = pygame.font.Font(None, 47)
        self.heading = pygame.font.Font(None, 29)
        self.body = pygame.font.Font(None, 23)
        self.small = pygame.font.Font(None, 19)
        self.metric = pygame.font.Font(None, 43)

    @staticmethod
    def _text(surface, text, font, color, x, y):
        surface.blit(font.render(str(text), True, pygame.Color(color)), (x, y))

    @staticmethod
    def _panel(surface, rect, color=PANEL):
        pygame.draw.rect(surface, pygame.Color(color), rect, border_radius=14)

    @staticmethod
    def _cell(surface, x, y, side, kind, ghost=False):
        color = pygame.Color(COLORS[kind])
        rect = pygame.Rect(x + 1, y + 1, side - 2, side - 2)
        if ghost:
            pygame.draw.rect(surface, color, rect, width=1, border_radius=5)
        else:
            pygame.draw.rect(surface, color, rect, border_radius=5)
            bright = pygame.Color(
                min(color.r + 24, 255), min(color.g + 24, 255), min(color.b + 24, 255)
            )
            pygame.draw.line(surface, bright, (x + 5, y + 4), (x + side - 6, y + 4), 2)

    def _piece_preview(self, surface, kind, rect, label):
        self._panel(surface, rect, BOARD)
        self._text(surface, label, self.small, MUTED, rect.x + 10, rect.y + 9)
        if kind is None:
            self._text(surface, "Empty", self.small, MUTED, rect.x + 13, rect.y + 44)
            return
        cells = SHAPES[kind]
        width = 1 + max(c for _, c in cells)
        height = 1 + max(r for r, _ in cells)
        side = 18
        x = rect.centerx - width * side // 2
        y = rect.centery + 8 - height * side // 2
        for row, column in cells:
            self._cell(surface, x + column * side, y + row * side, side, kind)

    def draw(self, surface, game, *, paused=False, demo=False):
        surface.fill(pygame.Color(BACKGROUND))
        self._text(surface, "Pastel Stack Lab", self.title, TEXT, 27, 20)
        subtitle = (
            "Deterministic autoplay demonstration" if demo else "A colorful falling-shape challenge"
        )
        self._text(surface, subtitle, self.body, MUTED, 30, 68)
        self._panel(surface, pygame.Rect(24, 105, 495, 608))
        self._text(surface, f"BOARD   {game.width} × {game.height}", self.small, MUTED, 40, 117)
        side = min(34, 465 // game.width, 550 // game.height)
        origin_x = 24 + (495 - side * game.width) // 2
        origin_y = 144 + (550 - side * game.height) // 2
        for row in range(game.height):
            for column in range(game.width):
                x, y = origin_x + column * side, origin_y + row * side
                pygame.draw.rect(
                    surface,
                    pygame.Color(BOARD),
                    (x + 1, y + 1, side - 2, side - 2),
                    border_radius=4,
                )
                kind = game.board[row][column]
                if kind:
                    self._cell(surface, x, y, side, kind)
        if not game.game_over:
            for row, column in game.landing().cells:
                self._cell(
                    surface,
                    origin_x + column * side,
                    origin_y + row * side,
                    side,
                    game.current.kind,
                    ghost=True,
                )
            for row, column in game.current.cells:
                self._cell(
                    surface,
                    origin_x + column * side,
                    origin_y + row * side,
                    side,
                    game.current.kind,
                )
        if game.clear_flash > 0 and game.last_clear:
            pygame.draw.rect(
                surface,
                pygame.Color(MINT),
                (origin_x - 3, origin_y - 3, side * game.width + 6, side * game.height + 6),
                width=3,
                border_radius=10,
            )
            self._text(surface, f"+{game.last_clear} rows cleared!", self.heading, MINT, 40, 690)

        self._panel(surface, pygame.Rect(536, 105, 480, 608))
        for i, (label, value, color) in enumerate(
            [
                ("SCORE", game.score, MINT),
                ("ROWS", game.lines, PINK),
                ("LEVEL", game.level, LAVENDER),
            ]
        ):
            rect = pygame.Rect(551 + 154 * i, 120, 144, 86)
            self._panel(surface, rect, BOARD)
            self._text(surface, label, self.small, MUTED, rect.x + 12, rect.y + 11)
            self._text(surface, f"{value:,}", self.metric, color, rect.x + 10, rect.y + 35)
        self._text(surface, "Upcoming shapes", self.heading, TEXT, 555, 220)
        for i, kind in enumerate(game.preview):
            self._piece_preview(surface, kind, pygame.Rect(551 + i * 110, 253, 102, 97), str(i + 1))
        self._piece_preview(surface, game.hold_kind, pygame.Rect(881, 253, 119, 97), "Reserve")

        self._text(surface, "Shape distribution", self.heading, TEXT, 555, 366)
        maximum = max([1, *game.counts.values()])
        for i, kind in enumerate(SHAPES):
            y = 401 + i * 24
            self._text(surface, kind, self.small, COLORS[kind], 555, y - 1)
            pygame.draw.rect(surface, pygame.Color(BOARD), (577, y, 344, 15), border_radius=5)
            length = int(344 * game.counts[kind] / maximum)
            if length:
                pygame.draw.rect(
                    surface, pygame.Color(COLORS[kind]), (577, y, length, 15), border_radius=5
                )
            self._text(surface, game.counts[kind], self.small, TEXT, 938, y - 2)
        self._text(surface, "Recent row clears", self.heading, TEXT, 555, 578)
        for i, count in enumerate(game.history):
            x = 555 + i * 13
            color = MINT if count else "#43546d"
            height = 10 + count * 10
            pygame.draw.rect(
                surface, pygame.Color(color), (x, 646 - height, 9, height), border_radius=3
            )
        self._text(
            surface,
            f"Placed {game.pieces_locked}   |   Best chain {game.best_streak}",
            self.body,
            MUTED,
            555,
            657,
        )
        self._text(
            surface,
            "LEFT / RIGHT move   DOWN descend   Z / X rotate   SPACE drop   SHIFT reserve   P pause   R restart",
            self.small,
            MUTED,
            26,
            728,
        )
        if paused or game.game_over:
            overlay = pygame.Surface(surface.get_size(), pygame.SRCALPHA)
            overlay.fill((14, 20, 34, 160))
            surface.blit(overlay, (0, 0))
            box = pygame.Rect(325, 295, 390, 140)
            self._panel(surface, box)
            label = "Run complete" if game.game_over else "Paused"
            self._text(surface, label, self.title, TEXT, box.x + 32, box.y + 24)
            self._text(
                surface,
                "R to restart" if game.game_over else "P to continue",
                self.body,
                MUTED,
                box.x + 35,
                box.y + 85,
            )
