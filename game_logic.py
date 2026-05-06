from dataclasses import dataclass
from typing import List, Tuple, Set
import random


@dataclass(frozen=True)
class Difficulty:
    name: str
    rows: int
    cols: int
    mines: int
    multiplier: float


DIFFICULTIES = {
    "easy": Difficulty("Лёгкий", 9, 9, 10, 1.0),
    "medium": Difficulty("Средний", 16, 16, 40, 1.2),
    "hard": Difficulty("Сложный", 16, 30, 99, 1.5),
}


class MinesweeperGame:
    def __init__(self, difficulty: Difficulty):
        self.difficulty = difficulty
        self.rows = difficulty.rows
        self.cols = difficulty.cols
        self.mine_count = difficulty.mines

        # Я храню состояние каждой клетки: мина/открыта/флаг/число рядом.
        self.is_mine: List[List[bool]] = [[False] * self.cols for _ in range(self.rows)]
        self.is_open: List[List[bool]] = [[False] * self.cols for _ in range(self.rows)]
        self.is_flagged: List[List[bool]] = [[False] * self.cols for _ in range(self.rows)]
        self.neighbor_mines: List[List[int]] = [[0] * self.cols for _ in range(self.rows)]

        # Я откладываю генерацию мин до первого клика, чтобы первый ход был безопасным.
        self.first_click_done = False
        self.game_over = False
        self.win = False
        self.score = 0
        self._rewarded_mine_flags: Set[Tuple[int, int]] = set()

    def reset(self, difficulty: Difficulty | None = None) -> None:
        if difficulty is not None:
            self.difficulty = difficulty
        self.__init__(self.difficulty)

    def in_bounds(self, r: int, c: int) -> bool:
        return 0 <= r < self.rows and 0 <= c < self.cols

    def neighbors(self, r: int, c: int):
        for dr in (-1, 0, 1):
            for dc in (-1, 0, 1):
                if dr == 0 and dc == 0:
                    continue
                nr, nc = r + dr, c + dc
                if self.in_bounds(nr, nc):
                    yield nr, nc

    def _place_mines(self, safe_r: int, safe_c: int) -> None:
        # Я исключаю первую клетку и ее соседей из набора мин для комфортного старта.
        forbidden: Set[Tuple[int, int]] = {(safe_r, safe_c)}
        forbidden.update(self.neighbors(safe_r, safe_c))

        candidates = [
            (r, c)
            for r in range(self.rows)
            for c in range(self.cols)
            if (r, c) not in forbidden
        ]

        for r, c in random.sample(candidates, self.mine_count):
            self.is_mine[r][c] = True

        # Я пересчитываю числа мин вокруг для каждой клетки.
        for r in range(self.rows):
            for c in range(self.cols):
                if self.is_mine[r][c]:
                    self.neighbor_mines[r][c] = -1
                else:
                    self.neighbor_mines[r][c] = sum(
                        1 for nr, nc in self.neighbors(r, c) if self.is_mine[nr][nc]
                    )

    def toggle_flag(self, r: int, c: int) -> None:
        if self.game_over or self.win:
            return
        if not self.in_bounds(r, c):
            return
        if self.is_open[r][c]:
            return
        self.is_flagged[r][c] = not self.is_flagged[r][c]
        if self.is_flagged[r][c]:
            self._reward_flag_if_correct(r, c)

    def open_cell(self, r: int, c: int) -> None:
        if self.game_over or self.win:
            return
        if not self.in_bounds(r, c):
            return
        if self.is_open[r][c] or self.is_flagged[r][c]:
            return

        if not self.first_click_done:
            self._place_mines(r, c)
            self.first_click_done = True
            # Я засчитываю корректные флаги, которые могли быть выставлены до первого клика.
            self._reward_existing_correct_flags()

        if self.is_mine[r][c]:
            # Я открываю все мины при поражении.
            self.game_over = True
            for rr in range(self.rows):
                for cc in range(self.cols):
                    if self.is_mine[rr][cc]:
                        self.is_open[rr][cc] = True
            return

        # Я использую flood fill для пустых клеток.
        self._flood_open(r, c)
        self._check_win()

    def _flood_open(self, start_r: int, start_c: int) -> None:
        stack = [(start_r, start_c)]
        visited = set()

        while stack:
            r, c = stack.pop()
            if (r, c) in visited:
                continue
            visited.add((r, c))

            if self.is_open[r][c] or self.is_flagged[r][c]:
                continue

            self.is_open[r][c] = True

            # Я расширяю область только из клеток с нулем соседних мин.
            if self.neighbor_mines[r][c] == 0:
                for nr, nc in self.neighbors(r, c):
                    if not self.is_open[nr][nc] and not self.is_mine[nr][nc]:
                        stack.append((nr, nc))

    def _check_win(self) -> None:
        # Я считаю победу, когда открыты все не-минные клетки.
        for r in range(self.rows):
            for c in range(self.cols):
                if not self.is_mine[r][c] and not self.is_open[r][c]:
                    return
        self.win = True

    def _reward_existing_correct_flags(self) -> None:
        for rr in range(self.rows):
            for cc in range(self.cols):
                if self.is_flagged[rr][cc]:
                    self._reward_flag_if_correct(rr, cc)

    def _reward_flag_if_correct(self, r: int, c: int) -> None:
        if not self.first_click_done:
            return
        if not self.is_mine[r][c]:
            return
        if (r, c) in self._rewarded_mine_flags:
            return
        # Я начисляю очки один раз за каждую корректно отмеченную мину.
        self.score += int(100 * self.difficulty.multiplier)
        self._rewarded_mine_flags.add((r, c))

    def remaining_mines_estimate(self) -> int:
        flagged = sum(
            1 for r in range(self.rows) for c in range(self.cols) if self.is_flagged[r][c]
        )
        return max(0, self.mine_count - flagged)