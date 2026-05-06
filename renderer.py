import pygame
from game_logic import MinesweeperGame


class Renderer:
    def __init__(self, cell_size: int = 30, top_panel_h: int = 116):
        self.cell_size = cell_size
        self.top_panel_h = top_panel_h
        self.outer_pad = 16

        # Я использую более современную палитру с мягким контрастом и акцентом.
        self.bg = (17, 24, 39)
        self.panel = (30, 41, 59)
        self.panel_border = (51, 65, 85)
        self.closed_cell = (51, 65, 85)
        self.open_cell = (226, 232, 240)
        self.cell_border = (100, 116, 139)
        self.flag_color = (248, 113, 113)
        self.mine_color = (15, 23, 42)
        self.text_color = (241, 245, 249)
        self.muted_text = (148, 163, 184)
        self.mine_bubble = (127, 29, 29)
        self.win_bubble = (21, 128, 61)
        self.play_bubble = (30, 64, 175)

        self.number_colors = {
            1: (37, 99, 235),
            2: (22, 163, 74),
            3: (220, 38, 38),
            4: (124, 58, 237),
            5: (234, 88, 12),
            6: (8, 145, 178),
            7: (31, 41, 55),
            8: (100, 116, 139),
        }

        pygame.font.init()
        self.font = pygame.font.SysFont("segoe ui", 20, bold=True)
        self.small_font = pygame.font.SysFont("segoe ui", 16)
        self.cell_font = pygame.font.SysFont("segoe ui", 18, bold=True)

    def window_size(self, game: MinesweeperGame) -> tuple[int, int]:
        width = game.cols * self.cell_size + self.outer_pad * 2
        height = self.top_panel_h + game.rows * self.cell_size + self.outer_pad
        return width, height

    def _board_origin(self, screen: pygame.Surface, game: MinesweeperGame) -> tuple[int, int]:
        board_w = game.cols * self.cell_size
        x = (screen.get_width() - board_w) // 2
        y = self.top_panel_h
        return x, y

    def screen_to_cell(self, x: int, y: int, game: MinesweeperGame) -> tuple[int, int] | None:
        if y < self.top_panel_h:
            return None
        board_x = self.outer_pad
        if hasattr(self, "_last_screen_width"):
            board_x = (self._last_screen_width - game.cols * self.cell_size) // 2
        c = (x - board_x) // self.cell_size
        r = (y - self.top_panel_h) // self.cell_size
        if 0 <= r < game.rows and 0 <= c < game.cols:
            return r, c
        return None

    def draw(self, screen: pygame.Surface, game: MinesweeperGame, difficulty_label: str) -> None:
        self._last_screen_width = screen.get_width()
        screen.fill(self.bg)
        self._draw_panel(screen, game, difficulty_label)
        self._draw_grid(screen, game)

    def _draw_chip(self, screen: pygame.Surface, text: str, x: int, y: int, bg: tuple[int, int, int]) -> None:
        text_surf = self.small_font.render(text, True, self.text_color)
        chip_rect = pygame.Rect(x, y, text_surf.get_width() + 20, text_surf.get_height() + 10)
        pygame.draw.rect(screen, bg, chip_rect, border_radius=10)
        screen.blit(text_surf, (chip_rect.x + 10, chip_rect.y + 5))

    def _draw_panel(self, screen: pygame.Surface, game: MinesweeperGame, difficulty_label: str) -> None:
        width = screen.get_width()
        panel_rect = pygame.Rect(0, 0, width, self.top_panel_h)
        pygame.draw.rect(screen, self.panel, panel_rect)
        pygame.draw.line(screen, self.panel_border, (0, self.top_panel_h - 1), (width, self.top_panel_h - 1), 1)

        mines_left = game.remaining_mines_estimate()
        status = "Игра идет"
        status_bubble = self.play_bubble
        if game.game_over:
            status = "Поражение"
            status_bubble = self.mine_bubble
        elif game.win:
            status = "Победа"
            status_bubble = self.win_bubble

        # Я развожу информацию по трем строкам, чтобы ничего не накладывалось.
        mines_text = f"Мины: {mines_left}"
        mines_surf = self.font.render(mines_text, True, self.text_color)
        screen.blit(mines_surf, (self.outer_pad, 10))

        self._draw_chip(screen, f"Статус: {status}", width - 154 - self.outer_pad, 10, status_bubble)

        diff_text = f"Сложность: {difficulty_label}"
        diff_surf = self.small_font.render(diff_text, True, self.text_color)
        diff_x = (width - diff_surf.get_width()) // 2
        screen.blit(diff_surf, (diff_x, 48))

        help_text = "ЛКМ открыть  |  ПКМ флаг  |  R рестарт  |  1/2/3 уровень"
        help_surf = self.small_font.render(help_text, True, self.muted_text)
        help_x = (width - help_surf.get_width()) // 2
        screen.blit(help_surf, (help_x, 76))

    def _draw_grid(self, screen: pygame.Surface, game: MinesweeperGame) -> None:
        board_x, board_y = self._board_origin(screen, game)
        for r in range(game.rows):
            for c in range(game.cols):
                x = board_x + c * self.cell_size
                y = board_y + r * self.cell_size
                rect = pygame.Rect(x, y, self.cell_size, self.cell_size)

                if game.is_open[r][c]:
                    pygame.draw.rect(screen, self.open_cell, rect, border_radius=6)
                    if game.is_mine[r][c]:
                        # Я рисую мину как контрастный круг, чтобы она читалась в новом стиле.
                        pygame.draw.circle(
                            screen,
                            self.mine_color,
                            rect.center,
                            self.cell_size // 4,
                        )
                    else:
                        n = game.neighbor_mines[r][c]
                        if n > 0:
                            txt = self.cell_font.render(str(n), True, self.number_colors.get(n, (0, 0, 0)))
                            tx = rect.x + (self.cell_size - txt.get_width()) // 2
                            ty = rect.y + (self.cell_size - txt.get_height()) // 2
                            screen.blit(txt, (tx, ty))
                else:
                    pygame.draw.rect(screen, self.closed_cell, rect, border_radius=6)
                    if game.is_flagged[r][c]:
                        # Я делаю флаг чуть чище визуально: тонкое древко и аккуратный треугольник.
                        pole_x = rect.x + self.cell_size // 3 - 1
                        pole_top = rect.y + self.cell_size // 5 + 1
                        pole_bottom = rect.y + self.cell_size - self.cell_size // 5
                        pygame.draw.line(screen, self.mine_color, (pole_x, pole_top), (pole_x, pole_bottom), 2)

                        flag_points = [
                            (pole_x, pole_top),
                            (pole_x + self.cell_size // 3, pole_top + self.cell_size // 5),
                            (pole_x, pole_top + self.cell_size // 3),
                        ]
                        pygame.draw.polygon(screen, self.flag_color, flag_points)

                pygame.draw.rect(screen, self.cell_border, rect, 1, border_radius=6)