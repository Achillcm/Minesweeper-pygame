import sys
import pygame

from game_logic import MinesweeperGame, DIFFICULTIES
from renderer import Renderer


def difficulty_key_to_name(key: int) -> str | None:
    if key == pygame.K_1:
        return "easy"
    if key == pygame.K_2:
        return "medium"
    if key == pygame.K_3:
        return "hard"
    return None


def create_game_and_screen(renderer: Renderer, difficulty_name: str):
    difficulty = DIFFICULTIES[difficulty_name]
    game = MinesweeperGame(difficulty)
    w, h = renderer.window_size(game)
    screen = pygame.display.set_mode((w, h))
    return game, screen


def main():
    pygame.init()
    pygame.display.set_caption("Сапёр (Pygame)")
    clock = pygame.time.Clock()

    # Я использую параметры по умолчанию из рендера, чтобы UI оставался консистентным.
    renderer = Renderer()
    current_difficulty = "easy"
    game, screen = create_game_and_screen(renderer, current_difficulty)

    running = True
    while running:
        # Я обрабатываю события ввода каждый кадр.
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_r:
                    game.reset()
                else:
                    diff = difficulty_key_to_name(event.key)
                    if diff:
                        current_difficulty = diff
                        game, screen = create_game_and_screen(renderer, current_difficulty)

            elif event.type == pygame.MOUSEBUTTONDOWN:
                pos = pygame.mouse.get_pos()
                cell = renderer.screen_to_cell(pos[0], pos[1], game)
                if cell is None:
                    continue

                r, c = cell
                if event.button == 1:  # ЛКМ
                    game.open_cell(r, c)
                elif event.button == 3:  # ПКМ
                    game.toggle_flag(r, c)

        renderer.draw(screen, game, DIFFICULTIES[current_difficulty].name)
        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()