import pygame
from game_logic import MinesweeperGame


class Renderer:
    def __init__(self, cell_size: int = 28, top_panel_h: int = 70):
        self.cell_size = cell_size
        self.top_panel_h = top_panel_h

        # Я задаю базовую палитру для интерфейса.
        self.bg = (28, 30, 36)
        self.panel = (43, 45, 54)
        self.grid_light = (220, 220, 220)
        self.grid_dark = (180, 180, 180)
        self.closed_cell = (120, 120, 130)
        self.open_cell = (200, 200, 210)
        self.flag_color = (220, 50, 50)
        self.mine_color = (30, 30, 30)
        self.text_color = (240, 240, 240)

        self.number_colors = {
            1: (25, 118, 210),
            2: (46, 125, 50),
            3: (198, 40, 40),
            4: (123, 31, 162),
            5: (255, 143, 0),
            6: (0, 151, 167),
            7: (66, 66, 66),
            8: (85, 139, 47),
        }

        pygame.font.init()
        self.font = pygame.font.SysFont("arial", 20, bold=True)
        self.small_font = pygame.font.SysFont("arial", 16)

    def window_size(self, game: MinesweeperGame) -> tuple[int, int]:
        width = game.cols * self.cell_size
        height = self.top_panel_h + game.rows * self.cell_size
        return width, height

    def screen_to_cell(self, x: int, y: int, game: MinesweeperGame) -> tuple[int, int] | None:
        if y < self.top_panel_h:
            return None
        c = x // self.cell_size
        r = (y - self.top_panel_h) // self.cell_size
        if 0 <= r < game.rows and 0 <= c < game.cols:
            return r, c
        return None

    def draw(self, screen: pygame.Surface, game: MinesweeperGame, difficulty_label: str) -> None:
        screen.fill(self.bg)
        self._draw_panel(screen, game, difficulty_label)
        self._draw_grid(screen, game)

    def _draw_panel(self, screen: pygame.Surface, game: MinesweeperGame, difficulty_label: str) -> None:
        width, _ = screen.get_size()
        pygame.draw.rect(screen, self.panel, (0, 0, width, self.top_panel_h))

        mines_left = game.remaining_mines_estimate()
        status = "Игра идет"
        if game.game_over:
            status = "Поражение"
        elif game.win:
            status = "Победа"

        # Я вывожу текстовые подсказки и текущий статус.
        left_text = f"Мины: {mines_left}"
        center_text = f"Сложность: {difficulty_label}"
        right_text = f"Статус: {status}"

        left_surf = self.font.render(left_text, True, self.text_color)
        center_surf = self.small_font.render(center_text, True, self.text_color)
        right_surf = self.font.render(right_text, True, self.text_color)

        screen.blit(left_surf, (12, 10))
        screen.blit(center_surf, (12, 38))
        screen.blit(right_surf, (width - right_surf.get_width() - 12, 10))

        help_text = "ЛКМ: открыть | ПКМ: флаг | R: рестарт | 1/2/3: сложность"
        help_surf = self.small_font.render(help_text, True, self.text_color)
        screen.blit(help_surf, (width // 2 - help_surf.get_width() // 2, 38))

    def _draw_grid(self, screen: pygame.Surface, game: MinesweeperGame) -> None:
        for r in range(game.rows):
            for c in range(game.cols):
                x = c * self.cell_size
                y = self.top_panel_h + r * self.cell_size
                rect = pygame.Rect(x, y, self.cell_size, self.cell_size)

                if game.is_open[r][c]:
                    pygame.draw.rect(screen, self.open_cell, rect)
                    if game.is_mine[r][c]:
                        # Я рисую мину как круг.
                        pygame.draw.circle(
                            screen,
                            self.mine_color,
                            rect.center,
                            self.cell_size // 4
                        )
                    else:
                        n = game.neighbor_mines[r][c]
                        if n > 0:
                            txt = self.font.render(str(n), True, self.number_colors.get(n, (0, 0, 0)))
                            tx = rect.x + (self.cell_size - txt.get_width()) // 2
                            ty = rect.y + (self.cell_size - txt.get_height()) // 2
                            screen.blit(txt, (tx, ty))
                else:
                    pygame.draw.rect(screen, self.closed_cell, rect)
                    if game.is_flagged[r][c]:
                        # Я рисую флаг простым треугольником и древком.
                        pole_x = rect.x + self.cell_size // 3
                        pole_top = rect.y + self.cell_size // 5
                        pole_bottom = rect.y + self.cell_size - self.cell_size // 5
                        pygame.draw.line(screen, (30, 30, 30), (pole_x, pole_top), (pole_x, pole_bottom), 2)

                        flag_points = [
                            (pole_x, pole_top),
                            (pole_x + self.cell_size // 3, pole_top + self.cell_size // 6),
                            (pole_x, pole_top + self.cell_size // 3),
                        ]
                        pygame.draw.polygon(screen, self.flag_color, flag_points)

                # Я рисую сетку поверх клеток.
                pygame.draw.rect(screen, self.grid_dark, rect, 1)