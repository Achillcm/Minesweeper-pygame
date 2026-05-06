import sys
import random
import pygame

from game_logic import MinesweeperGame, DIFFICULTIES
from renderer import Renderer
from records import add_record, load_records, save_records
from sounds import SoundManager

MOB_NAMES = [
    "Ketra Orc",
    "Varka Silenos",
    "Lilim Knight",
    "Nephilim Warrior",
    "Doom Guard",
    "Kaim Vanul",
    "Leto Lizardman",
    "Timak Orc",
    "Fettered Soul",
    "Harit Lizardman",
    "Death Blader",
    "Bloody Queen",
]

def next_difficulty_name(current: str) -> str:
    order = ["easy", "medium", "hard"]
    idx = (order.index(current) + 1) % len(order)
    return order[idx]


def main():
    pygame.init()
    pygame.display.set_caption("Mine Punk Sweeper")
    clock = pygame.time.Clock()

    renderer = Renderer()
    w, h = renderer.window_size()
    screen = pygame.display.set_mode((w, h), pygame.NOFRAME)

    current_difficulty = "easy"
    game = MinesweeperGame(DIFFICULTIES[current_difficulty])
    game_state = "menu"
    records = load_records()
    click_anim = None
    explode_started_at = 0
    round_started_at = 0
    round_elapsed_ms = 0
    win_name_input = ""
    sounds = SoundManager()

    running = True
    while running:
        tick = pygame.time.get_ticks()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False

            elif event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    if game_state == "name_input":
                        game_state = "menu"
                        win_name_input = ""
                        continue
                    if game_state == "menu":
                        running = False
                    else:
                        game_state = "menu"
                elif game_state == "name_input":
                    if event.key == pygame.K_RETURN:
                        records = add_record(
                            records,
                            win_name_input or random.choice(MOB_NAMES),
                            round_elapsed_ms,
                            game.score,
                            DIFFICULTIES[current_difficulty].name,
                        )
                        save_records(records)
                        game_state = "menu"
                        win_name_input = ""
                    elif event.key == pygame.K_BACKSPACE:
                        win_name_input = win_name_input[:-1]
                    else:
                        if event.unicode and event.unicode.isprintable() and len(win_name_input) < 24:
                            win_name_input += event.unicode

            elif event.type == pygame.MOUSEBUTTONDOWN:
                pos = event.pos
                action = renderer.action_at(pos)

                if game_state == "menu":
                    if action == "menu_new_game":
                        game = MinesweeperGame(DIFFICULTIES[current_difficulty])
                        click_anim = None
                        round_started_at = tick
                        round_elapsed_ms = 0
                        game_state = "playing"
                    elif action == "menu_change_difficulty":
                        current_difficulty = next_difficulty_name(current_difficulty)
                    elif action == "menu_exit":
                        running = False

                elif game_state == "playing":
                    if action == "game_menu":
                        game_state = "menu"
                    elif action == "game_restart":
                        game = MinesweeperGame(DIFFICULTIES[current_difficulty])
                        click_anim = None
                        round_started_at = tick
                        round_elapsed_ms = 0
                    else:
                        cell = renderer.screen_to_cell(pos[0], pos[1], game)
                        if cell is not None:
                            r, c = cell
                            if event.button == 1:
                                click_anim = {"cell": (r, c), "start": tick}
                                sounds.play("click")
                                if not game.first_click_done:
                                    round_started_at = tick
                                game.open_cell(r, c)
                                if game.first_click_done:
                                    round_elapsed_ms = tick - round_started_at
                                if game.game_over:
                                    explode_started_at = tick
                                    sounds.play("explosion")
                                    game_state = "explosion"
                                elif game.win:
                                    game_state = "name_input"
                                    win_name_input = random.choice(MOB_NAMES)
                            elif event.button == 3:
                                game.toggle_flag(r, c)
                                sounds.play("flag")

                elif game_state == "explosion":
                    if action == "loss_back_menu":
                        game_state = "menu"

        if game_state == "menu":
            renderer.draw_menu(screen, DIFFICULTIES[current_difficulty].name, records, tick)
        elif game_state == "playing":
            if game.first_click_done:
                round_elapsed_ms = tick - round_started_at
            renderer.draw_game(
                screen,
                game,
                DIFFICULTIES[current_difficulty].name,
                click_anim,
                tick,
                records,
                round_elapsed_ms,
                pygame.mouse.get_pos(),
            )
        elif game_state == "explosion":
            renderer.draw_loss_overlay(screen, game.score, game, tick, explode_started_at)
        elif game_state == "name_input":
            renderer.draw_game(
                screen,
                game,
                DIFFICULTIES[current_difficulty].name,
                click_anim,
                tick,
                records,
                round_elapsed_ms,
                pygame.mouse.get_pos(),
            )
            renderer.draw_name_prompt(screen, win_name_input)

        pygame.display.flip()
        clock.tick(60)

    pygame.quit()
    sys.exit()


if __name__ == "__main__":
    main()