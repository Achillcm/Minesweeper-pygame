import math
import pygame
from game_logic import MinesweeperGame


class Renderer:
    def __init__(self):
        self.window_w = 1400
        self.window_h = 900
        self.border = 50
        self.top_panel_h = 120
        self.cell_size = 28
        self.ui_rects = {}

        # Я собираю палитру в стиле яркого панк-неона с темной подложкой.
        self.bg_top = (23, 17, 45)
        self.bg_bottom = (7, 10, 22)
        self.neon_a = (222, 56, 255)
        self.neon_b = (60, 203, 255)
        self.panel = (21, 26, 44)
        self.panel_line = (95, 109, 167)
        self.text = (236, 244, 255)
        self.muted = (154, 173, 214)
        self.board_frame = (56, 32, 92)
        self.board_inner = (26, 22, 35)
        self.cell_dirt = (107, 72, 38)
        self.cell_dirt_dark = (78, 49, 26)
        self.cell_open = (191, 176, 143)
        self.cell_open_alt = (174, 160, 129)
        self.cell_open_hi = (217, 203, 166)
        self.cell_edge = (68, 49, 31)
        self.mine_color = (22, 24, 34)
        self.flag = (245, 84, 84)

        self.number_colors = {
            1: (76, 139, 255),
            2: (78, 190, 84),
            3: (255, 98, 88),
            4: (159, 112, 255),
            5: (255, 179, 79),
            6: (78, 214, 214),
            7: (45, 50, 62),
            8: (220, 230, 255),
        }

        pygame.font.init()
        self.title_font = pygame.font.SysFont("segoe ui", 56, bold=True)
        self.font = pygame.font.SysFont("segoe ui", 24, bold=True)
        self.small = pygame.font.SysFont("segoe ui", 18)
        self.cell_font = pygame.font.SysFont("segoe ui", 22, bold=True)

    def window_size(self) -> tuple[int, int]:
        return self.window_w, self.window_h

    def _layout_board(self, game: MinesweeperGame) -> tuple[pygame.Rect, pygame.Rect]:
        usable_w = self.window_w - self.border * 2 - 320
        usable_h = self.window_h - self.top_panel_h - self.border - 30
        self.cell_size = max(20, min(40, min(usable_w // game.cols, usable_h // game.rows)))
        board_w = self.cell_size * game.cols
        board_h = self.cell_size * game.rows
        board_rect = pygame.Rect(
            self.border + 20,
            self.top_panel_h + self.border,
            board_w,
            board_h,
        )
        outer = board_rect.inflate(self.border * 2, self.border * 2)
        return board_rect, outer

    def screen_to_cell(self, x: int, y: int, game: MinesweeperGame) -> tuple[int, int] | None:
        board_rect, _ = self._layout_board(game)
        if not board_rect.collidepoint(x, y):
            return None
        c = (x - board_rect.x) // self.cell_size
        r = (y - board_rect.y) // self.cell_size
        if 0 <= r < game.rows and 0 <= c < game.cols:
            return r, c
        return None

    def action_at(self, pos: tuple[int, int]) -> str | None:
        for action, rect in self.ui_rects.items():
            if rect.collidepoint(pos):
                return action
        return None

    def _draw_background(self, screen: pygame.Surface, tick: int) -> None:
        for y in range(self.window_h):
            t = y / max(1, self.window_h - 1)
            r = int(self.bg_top[0] * (1 - t) + self.bg_bottom[0] * t)
            g = int(self.bg_top[1] * (1 - t) + self.bg_bottom[1] * t)
            b = int(self.bg_top[2] * (1 - t) + self.bg_bottom[2] * t)
            pygame.draw.line(screen, (r, g, b), (0, y), (self.window_w, y))
        pulse = 55 + int(30 * math.sin(tick * 0.004))
        pygame.draw.circle(screen, (*self.neon_a[:2], pulse), (210, 190), 170, 4)
        pygame.draw.circle(screen, self.neon_b, (1130, 250), 220, 3)

    def _draw_button(self, screen: pygame.Surface, rect: pygame.Rect, label: str) -> None:
        pygame.draw.rect(screen, (52, 45, 90), rect, border_radius=14)
        pygame.draw.rect(screen, self.neon_b, rect, 2, border_radius=14)
        txt = self.small.render(label, True, self.text)
        screen.blit(txt, (rect.centerx - txt.get_width() // 2, rect.centery - txt.get_height() // 2))

    def draw_menu(self, screen: pygame.Surface, difficulty_label: str, records: list[dict], tick: int) -> None:
        self.ui_rects = {}
        self._draw_background(screen, tick)
        title = self.title_font.render("MINE PUNK SWEEPER", True, self.text)
        screen.blit(title, (self.window_w // 2 - title.get_width() // 2, 70))

        card = pygame.Rect(130, 180, 520, 560)
        pygame.draw.rect(screen, self.panel, card, border_radius=22)
        pygame.draw.rect(screen, self.panel_line, card, 2, border_radius=22)
        heading = self.font.render("ГЛАВНОЕ МЕНЮ", True, self.text)
        screen.blit(heading, (card.x + 30, card.y + 26))

        btn_new = pygame.Rect(card.x + 30, card.y + 95, card.width - 60, 58)
        btn_diff = pygame.Rect(card.x + 30, card.y + 173, card.width - 60, 58)
        btn_exit = pygame.Rect(card.x + 30, card.y + 251, card.width - 60, 58)
        self._draw_button(screen, btn_new, "Новая игра")
        self._draw_button(screen, btn_diff, f"Сложность: {difficulty_label}")
        self._draw_button(screen, btn_exit, "Выход")
        self.ui_rects["menu_new_game"] = btn_new
        self.ui_rects["menu_change_difficulty"] = btn_diff
        self.ui_rects["menu_exit"] = btn_exit

        lb = pygame.Rect(720, 180, 550, 560)
        pygame.draw.rect(screen, self.panel, lb, border_radius=22)
        pygame.draw.rect(screen, self.panel_line, lb, 2, border_radius=22)
        lb_title = self.font.render("ТОП-5 РЕКОРДОВ", True, self.text)
        screen.blit(lb_title, (lb.x + 30, lb.y + 26))
        y = lb.y + 90
        if not records:
            empty = self.small.render("Пока пусто. Выиграй первую катку!", True, self.muted)
            screen.blit(empty, (lb.x + 30, y))
        for idx, rec in enumerate(records[:5], start=1):
            name = str(rec.get("name", "Unknown"))
            sec = int(rec.get("time_ms", 0) // 1000)
            score = int(rec.get("score", 0))
            diff = str(rec.get("difficulty", "-"))
            line = self.small.render(f"{idx:02d}. {name} - {sec}с", True, self.text)
            line2 = self.small.render(f"{diff}, {score} очков", True, self.muted)
            screen.blit(line, (lb.x + 30, y))
            screen.blit(line2, (lb.x + 30, y + 20))
            y += 56

    def draw_game(
        self,
        screen: pygame.Surface,
        game: MinesweeperGame,
        difficulty_label: str,
        click_anim: dict | None,
        tick: int,
        top_records: list[dict],
        elapsed_ms: int,
        mouse_pos: tuple[int, int],
    ) -> None:
        self.ui_rects = {}
        self._draw_background(screen, tick)
        board_rect, outer = self._layout_board(game)
        pygame.draw.rect(screen, self.board_frame, outer, border_radius=26)
        pygame.draw.rect(screen, self.board_inner, outer.inflate(-10, -10), border_radius=22)
        pygame.draw.rect(screen, self.panel, (0, 0, self.window_w, self.top_panel_h))
        pygame.draw.line(screen, self.panel_line, (0, self.top_panel_h - 1), (self.window_w, self.top_panel_h - 1), 1)

        info = self.small.render(
            f"Сложность: {difficulty_label}   Мины: {game.remaining_mines_estimate()}   Очки: {game.score}   Время: {elapsed_ms // 1000:03d} c",
            True,
            self.text,
        )
        screen.blit(info, (50, 42))

        btn_menu = pygame.Rect(self.window_w - 300, 30, 120, 44)
        btn_restart = pygame.Rect(self.window_w - 160, 30, 120, 44)
        self._draw_button(screen, btn_menu, "Меню")
        self._draw_button(screen, btn_restart, "Рестарт")
        self.ui_rects["game_menu"] = btn_menu
        self.ui_rects["game_restart"] = btn_restart

        side = pygame.Rect(board_rect.right + 55, board_rect.y, 250, max(300, board_rect.height))
        pygame.draw.rect(screen, self.panel, side, border_radius=16)
        pygame.draw.rect(screen, self.panel_line, side, 2, border_radius=16)
        top_t = self.font.render("ТОП-5", True, self.text)
        screen.blit(top_t, (side.x + 20, side.y + 16))
        y = side.y + 58
        for i, rec in enumerate(top_records[:5], start=1):
            sec = int(rec.get("time_ms", 0) // 1000)
            line = self.small.render(
                f"{i}. {rec.get('name', 'Unknown')[:10]} {sec}s",
                True,
                self.text,
            )
            line2 = self.small.render(
                f"{rec.get('difficulty', '-')}, {rec.get('score', 0)} очк.",
                True,
                self.muted,
            )
            screen.blit(line, (side.x + 16, y))
            screen.blit(line2, (side.x + 16, y + 20))
            y += 56

        for r in range(game.rows):
            for c in range(game.cols):
                rect = pygame.Rect(
                    board_rect.x + c * self.cell_size,
                    board_rect.y + r * self.cell_size,
                    self.cell_size,
                    self.cell_size,
                )
                if game.is_open[r][c]:
                    self._draw_open_gradient_cell(screen, rect, (r + c) % 2 == 0)
                    if game.is_mine[r][c]:
                        pygame.draw.circle(screen, self.mine_color, rect.center, self.cell_size // 4)
                    elif game.neighbor_mines[r][c] > 0:
                        txt = self.cell_font.render(str(game.neighbor_mines[r][c]), True, self.number_colors[game.neighbor_mines[r][c]])
                        screen.blit(txt, (rect.centerx - txt.get_width() // 2, rect.centery - txt.get_height() // 2))
                else:
                    pygame.draw.rect(screen, self.cell_dirt_dark, rect, border_radius=7)
                    inner = rect.inflate(-4, -4)
                    pygame.draw.ellipse(screen, self.cell_dirt, inner)
                    if game.is_flagged[r][c]:
                        pole_x = rect.x + self.cell_size // 3
                        pygame.draw.line(screen, (35, 35, 35), (pole_x, rect.y + 7), (pole_x, rect.y + self.cell_size - 6), 2)
                        pygame.draw.polygon(
                            screen,
                            self.flag,
                            [
                                (pole_x, rect.y + 8),
                                (pole_x + self.cell_size // 3, rect.y + 14),
                                (pole_x, rect.y + 22),
                            ],
                        )
                pygame.draw.rect(screen, self.cell_edge, rect, 1, border_radius=6)

                if rect.collidepoint(mouse_pos):
                    # Я добавляю легкий hover-ореол, чтобы игрок чувствовал риск и фокус.
                    pygame.draw.rect(screen, (255, 220, 120), rect, 2, border_radius=7)
                    glow = pygame.Surface((rect.width, rect.height), pygame.SRCALPHA)
                    glow.fill((255, 190, 80, 42))
                    screen.blit(glow, rect.topleft)

        if click_anim:
            self._draw_shovel_animation(screen, board_rect, click_anim, tick)

    def _draw_open_gradient_cell(self, screen: pygame.Surface, rect: pygame.Rect, variant: bool) -> None:
        top = self.cell_open_hi if variant else self.cell_open
        bottom = self.cell_open if variant else self.cell_open_alt
        for i in range(rect.height):
            t = i / max(1, rect.height - 1)
            r = int(top[0] * (1 - t) + bottom[0] * t)
            g = int(top[1] * (1 - t) + bottom[1] * t)
            b = int(top[2] * (1 - t) + bottom[2] * t)
            pygame.draw.line(screen, (r, g, b), (rect.x, rect.y + i), (rect.right - 1, rect.y + i))
        pygame.draw.rect(screen, self.cell_edge, rect, 1, border_radius=6)

    def _draw_shovel_animation(
        self,
        screen: pygame.Surface,
        board_rect: pygame.Rect,
        click_anim: dict,
        tick: int,
    ) -> None:
        age = tick - click_anim["start"]
        if age > 280:
            return
        r, c = click_anim["cell"]
        cell_cx = board_rect.x + c * self.cell_size + self.cell_size // 2
        cell_cy = board_rect.y + r * self.cell_size + self.cell_size // 2
        progress = age / 280.0
        angle = -60 + 110 * progress
        length = self.cell_size + 16
        dx = int(math.cos(math.radians(angle)) * length)
        dy = int(math.sin(math.radians(angle)) * length)
        start = (cell_cx - dx // 2, cell_cy - dy // 2)
        end = (cell_cx + dx // 2, cell_cy + dy // 2)
        pygame.draw.line(screen, (196, 157, 101), start, end, 5)
        pygame.draw.circle(screen, (185, 190, 205), end, 8)

    def draw_loss_overlay(self, screen: pygame.Surface, score: int, game: MinesweeperGame, tick: int, explode_start: int) -> None:
        self.ui_rects = {}
        elapsed = tick - explode_start
        if elapsed < 900:
            self._draw_background(screen, tick)
            radius = 80 + int(elapsed * 1.2)
            pygame.draw.circle(screen, (255, 90, 60), (self.window_w // 2, self.window_h // 2), radius, 0)
            pygame.draw.circle(screen, (255, 200, 70), (self.window_w // 2, self.window_h // 2), radius // 2, 0)
            boom = self.title_font.render("BOOM!", True, (30, 15, 10))
            screen.blit(boom, (self.window_w // 2 - boom.get_width() // 2, 120))
            return

        screen.fill((0, 0, 0))
        lost = self.title_font.render("Поражение", True, (255, 255, 255))
        score_text = self.font.render(f"Очки: {score}", True, (255, 255, 255))
        screen.blit(lost, (130, 110))
        screen.blit(score_text, (130, 200))

        mini = self._draw_minimap(game)
        screen.blit(mini, (620, 170))
        cap = self.small.render("Разведанное поле", True, (220, 220, 220))
        screen.blit(cap, (620, 135))

        btn = pygame.Rect(130, 280, 220, 56)
        self._draw_button(screen, btn, "В главное меню")
        self.ui_rects["loss_back_menu"] = btn

    def draw_name_prompt(self, screen: pygame.Surface, name: str) -> None:
        overlay = pygame.Surface((self.window_w, self.window_h), pygame.SRCALPHA)
        overlay.fill((0, 0, 0, 180))
        screen.blit(overlay, (0, 0))
        card = pygame.Rect(350, 260, 700, 300)
        pygame.draw.rect(screen, self.panel, card, border_radius=20)
        pygame.draw.rect(screen, self.panel_line, card, 2, border_radius=20)
        t = self.font.render("Победа! Введи имя игрока", True, self.text)
        screen.blit(t, (card.x + 30, card.y + 40))
        field = pygame.Rect(card.x + 30, card.y + 110, card.width - 60, 64)
        pygame.draw.rect(screen, (14, 16, 30), field, border_radius=10)
        pygame.draw.rect(screen, self.neon_b, field, 2, border_radius=10)
        val = self.font.render(name or "_", True, self.text)
        screen.blit(val, (field.x + 16, field.y + 17))
        hint = self.small.render("Enter - сохранить результат, Esc - отмена", True, self.muted)
        screen.blit(hint, (card.x + 30, card.y + 210))

    def _draw_minimap(self, game: MinesweeperGame) -> pygame.Surface:
        scale = 8
        surf = pygame.Surface((game.cols * scale, game.rows * scale))
        surf.fill((18, 18, 18))
        for r in range(game.rows):
            for c in range(game.cols):
                rect = pygame.Rect(c * scale, r * scale, scale, scale)
                if game.is_open[r][c]:
                    color = (170, 170, 170)
                    if game.is_mine[r][c]:
                        color = (255, 100, 100)
                    pygame.draw.rect(surf, color, rect)
                elif game.is_flagged[r][c]:
                    pygame.draw.rect(surf, (255, 210, 100), rect)
                else:
                    pygame.draw.rect(surf, (62, 62, 62), rect)
        return pygame.transform.scale(surf, (game.cols * 12, game.rows * 12))