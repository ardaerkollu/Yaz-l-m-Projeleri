from __future__ import annotations

import argparse
import heapq
import os
import random
from dataclasses import dataclass
from typing import Iterable


WALL = "X"
PATH = " "
START = "B"
EXIT = "C"
PLAYER = "O"
SOLUTION = "*"


@dataclass(frozen=True)
class Point:
    row: int
    col: int


class Maze:
    def __init__(self, width: int, height: int, seed: int | None = None) -> None:
        self.width = self._normalize_size(width)
        self.height = self._normalize_size(height)
        self.random = random.Random(seed)
        self.grid = [[WALL for _ in range(self.width)] for _ in range(self.height)]
        self.start = Point(1, 1)
        self.exit = Point(self.height - 2, self.width - 2)
        self._generate()

    @staticmethod
    def _normalize_size(value: int) -> int:
        value = max(7, value)
        return value if value % 2 == 1 else value + 1

    def _generate(self) -> None:
        stack = [self.start]
        self.grid[self.start.row][self.start.col] = PATH

        while stack:
            current = stack[-1]
            neighbors = list(self._unvisited_neighbors(current))

            if not neighbors:
                stack.pop()
                continue

            next_cell = self.random.choice(neighbors)
            wall = Point((current.row + next_cell.row) // 2, (current.col + next_cell.col) // 2)
            self.grid[wall.row][wall.col] = PATH
            self.grid[next_cell.row][next_cell.col] = PATH
            stack.append(next_cell)

        self.grid[self.start.row][self.start.col] = START
        self.grid[self.exit.row][self.exit.col] = EXIT

    def _unvisited_neighbors(self, point: Point) -> Iterable[Point]:
        directions = [(-2, 0), (2, 0), (0, -2), (0, 2)]
        self.random.shuffle(directions)

        for row_delta, col_delta in directions:
            neighbor = Point(point.row + row_delta, point.col + col_delta)
            if 0 < neighbor.row < self.height - 1 and 0 < neighbor.col < self.width - 1:
                if self.grid[neighbor.row][neighbor.col] == WALL:
                    yield neighbor

    def is_walkable(self, point: Point) -> bool:
        if not (0 <= point.row < self.height and 0 <= point.col < self.width):
            return False
        return self.grid[point.row][point.col] != WALL

    def neighbors(self, point: Point) -> Iterable[Point]:
        for row_delta, col_delta in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            neighbor = Point(point.row + row_delta, point.col + col_delta)
            if self.is_walkable(neighbor):
                yield neighbor

    def draw(self, player: Point | None = None, solution: list[Point] | None = None) -> str:
        solution_cells = set(solution or [])
        rows: list[str] = []

        for row_index, row in enumerate(self.grid):
            characters: list[str] = []
            for col_index, cell in enumerate(row):
                point = Point(row_index, col_index)
                if player == point:
                    characters.append(PLAYER)
                elif point in solution_cells and cell not in (START, EXIT):
                    characters.append(SOLUTION)
                else:
                    characters.append(cell)
            rows.append("".join(characters))

        return "\n".join(" ".join(row) for row in rows)


def heuristic(a: Point, b: Point) -> int:
    return abs(a.row - b.row) + abs(a.col - b.col)


def solve_with_astar(maze: Maze) -> list[Point]:
    open_set: list[tuple[int, int, Point]] = []
    heapq.heappush(open_set, (0, 0, maze.start))

    came_from: dict[Point, Point] = {}
    g_score = {maze.start: 0}
    counter = 1

    while open_set:
        _, _, current = heapq.heappop(open_set)

        if current == maze.exit:
            return reconstruct_path(came_from, current)

        for neighbor in maze.neighbors(current):
            tentative_score = g_score[current] + 1
            if tentative_score >= g_score.get(neighbor, 10**9):
                continue

            came_from[neighbor] = current
            g_score[neighbor] = tentative_score
            priority = tentative_score + heuristic(neighbor, maze.exit)
            heapq.heappush(open_set, (priority, counter, neighbor))
            counter += 1

    return []


def reconstruct_path(came_from: dict[Point, Point], current: Point) -> list[Point]:
    path = [current]
    while current in came_from:
        current = came_from[current]
        path.append(current)
    path.reverse()
    return path


def clear_screen() -> None:
    os.system("cls" if os.name == "nt" else "clear")


def print_help() -> None:
    print("B = baslangic | C = cikis | O = sen | X = duvar | * = cozum")
    print("Komutlar: W yukari, A sol, S asagi, D sag, C cozum, Y yeni, Q cikis")
    print("Komutu yazip Enter'a basmalisin. Ornek: y + Enter")


def wants_new_maze(command: str) -> bool:
    return command in ("y", "yeni")


def play(width: int, height: int, seed: int | None) -> None:
    maze = Maze(width, height, seed)
    player = maze.start
    show_solution = False
    message = ""

    while True:
        clear_screen()
        solution = solve_with_astar(maze) if show_solution else None
        print(maze.draw(player=player, solution=solution))
        print()
        print_help()
        if message:
            print(message)
            message = ""
        print(f"Konum: ({player.row}, {player.col}) | Hedef: ({maze.exit.row}, {maze.exit.col})")

        if player == maze.exit:
            print("\nTebrikler, cikisi buldun!")
            choice = input("Yeni labirent icin Y yazip Enter'a bas, cikmak icin Q: ").strip().lower()
            if wants_new_maze(choice):
                maze = Maze(width, height, random.randint(1, 999_999))
                player = maze.start
                show_solution = False
                message = "Yeni labirent olusturuldu."
                continue
            break

        command = input("\nHamle: ").strip().lower()
        if command == "q":
            break
        if command == "c":
            show_solution = not show_solution
            continue
        if wants_new_maze(command):
            maze = Maze(width, height, random.randint(1, 999_999))
            player = maze.start
            show_solution = False
            message = "Yeni labirent olusturuldu."
            continue

        moves = {
            "w": Point(player.row - 1, player.col),
            "s": Point(player.row + 1, player.col),
            "a": Point(player.row, player.col - 1),
            "d": Point(player.row, player.col + 1),
        }
        next_position = moves.get(command)
        if next_position and maze.is_walkable(next_position):
            player = next_position


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Metin tabanli labirent oyunu ve A* cozucusu.")
    parser.add_argument("--width", type=int, default=15, help="Labirent genisligi. Cift sayilar bir ust tek sayiya yuvarlanir.")
    parser.add_argument("--height", type=int, default=9, help="Labirent yuksekligi. Cift sayilar bir ust tek sayiya yuvarlanir.")
    parser.add_argument("--seed", type=int, default=None, help="Ayni labirenti uretmek icin rastgelelik tohumu.")
    parser.add_argument("--solve-only", action="store_true", help="Oyunu baslatmadan labirenti ve A* cozum yolunu yazdir.")
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    if args.solve_only:
        maze = Maze(args.width, args.height, args.seed)
        solution = solve_with_astar(maze)
        print(maze.draw(solution=solution))
        print(f"\nCozum uzunlugu: {len(solution)} adim")
        return

    play(args.width, args.height, args.seed)


if __name__ == "__main__":
    main()
