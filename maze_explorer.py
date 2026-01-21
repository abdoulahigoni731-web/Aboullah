"""
Maze Explorer: generate a random maze, solve it with A*, and display it in Tkinter.
"""
import heapq
import random
import tkinter as tk
from typing import Dict, Iterable, List, Optional, Tuple

Cell = Tuple[int, int]
Grid = List[List[str]]

WALL = "#"
EMPTY = " "
START = "S"
GOAL = "G"
PATH = "."


def carve_maze(width: int, height: int, seed: Optional[int] = None) -> Grid:
    if seed is not None:
        random.seed(seed)
    grid = [[WALL for _ in range(width)] for _ in range(height)]

    def neighbors(cell: Cell) -> Iterable[Cell]:
        x, y = cell
        for dx, dy in ((2, 0), (-2, 0), (0, 2), (0, -2)):
            nx, ny = x + dx, y + dy
            if 1 <= nx < width - 1 and 1 <= ny < height - 1:
                yield nx, ny

    start = (1, 1)
    stack = [start]
    grid[start[1]][start[0]] = EMPTY
    while stack:
        current = stack[-1]
        options = [n for n in neighbors(current) if grid[n[1]][n[0]] == WALL]
        if not options:
            stack.pop()
            continue
        nx, ny = random.choice(options)
        wx, wy = (current[0] + nx) // 2, (current[1] + ny) // 2
        grid[wy][wx] = EMPTY
        grid[ny][nx] = EMPTY
        stack.append((nx, ny))

    return grid


def astar(grid: Grid, start: Cell, goal: Cell) -> Optional[List[Cell]]:
    def heuristic(a: Cell, b: Cell) -> int:
        return abs(a[0] - b[0]) + abs(a[1] - b[1])

    open_set: List[Tuple[int, Cell]] = []
    heapq.heappush(open_set, (0, start))
    came_from: Dict[Cell, Cell] = {}
    g_score = {start: 0}

    while open_set:
        _, current = heapq.heappop(open_set)
        if current == goal:
            path = [current]
            while current in came_from:
                current = came_from[current]
                path.append(current)
            return list(reversed(path))

        x, y = current
        for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1)):
            nx, ny = x + dx, y + dy
            if grid[ny][nx] == WALL:
                continue
            neighbor = (nx, ny)
            tentative = g_score[current] + 1
            if tentative < g_score.get(neighbor, 10**9):
                came_from[neighbor] = current
                g_score[neighbor] = tentative
                f_score = tentative + heuristic(neighbor, goal)
                heapq.heappush(open_set, (f_score, neighbor))

    return None


def render(grid: Grid, path: Optional[List[Cell]] = None) -> str:
    draw = [row[:] for row in grid]
    if path:
        for x, y in path[1:-1]:
            draw[y][x] = PATH
    return "\n".join("".join(row) for row in draw)


def draw_maze(canvas: tk.Canvas, grid: Grid, path: Optional[List[Cell]]) -> None:
    color_map = {
        WALL: "#1f2937",
        EMPTY: "#f9fafb",
        START: "#10b981",
        GOAL: "#ef4444",
        PATH: "#60a5fa",
    }
    rows, cols = len(grid), len(grid[0])
    cell_size = 18
    canvas.config(width=cols * cell_size, height=rows * cell_size)
    canvas.delete("all")
    for y, row in enumerate(grid):
        for x, cell in enumerate(row):
            fill = color_map.get(cell, "#000000")
            x0, y0 = x * cell_size, y * cell_size
            canvas.create_rectangle(
                x0,
                y0,
                x0 + cell_size,
                y0 + cell_size,
                fill=fill,
                outline="#e5e7eb",
            )

    if path:
        for x, y in path[1:-1]:
            x0, y0 = x * cell_size, y * cell_size
            canvas.create_rectangle(
                x0,
                y0,
                x0 + cell_size,
                y0 + cell_size,
                fill=color_map[PATH],
                outline="#e5e7eb",
            )


def build_app(grid: Grid, path: Optional[List[Cell]]) -> tk.Tk:
    root = tk.Tk()
    root.title("Maze Explorer")
    root.configure(bg="#f3f4f6")
    canvas = tk.Canvas(root, highlightthickness=0, bg="#f3f4f6")
    canvas.pack(padx=16, pady=(16, 8))

    button_frame = tk.Frame(root, bg="#f3f4f6")
    button_frame.pack(padx=16, pady=(0, 16))

    maze_state = {"grid": grid, "path": path, "seed": 7}

    def redraw() -> None:
        draw_maze(canvas, maze_state["grid"], maze_state["path"])

    def regenerate() -> None:
        maze_state["seed"] += 1
        new_grid = carve_maze(31, 21, seed=maze_state["seed"])
        start, goal = (1, 1), (len(new_grid[0]) - 2, len(new_grid) - 2)
        new_grid[start[1]][start[0]] = EMPTY
        new_grid[goal[1]][goal[0]] = EMPTY
        maze_state["path"] = astar(new_grid, start, goal)
        new_grid[start[1]][start[0]] = START
        new_grid[goal[1]][goal[0]] = GOAL
        maze_state["grid"] = new_grid
        redraw()

    def show_solution() -> None:
        if maze_state["path"] is None:
            grid_ref = maze_state["grid"]
            start = next(
                (x, y)
                for y, row in enumerate(grid_ref)
                for x, cell in enumerate(row)
                if cell == START
            )
            goal = next(
                (x, y)
                for y, row in enumerate(grid_ref)
                for x, cell in enumerate(row)
                if cell == GOAL
            )
            temp_grid = [row[:] for row in grid_ref]
            temp_grid[start[1]][start[0]] = EMPTY
            temp_grid[goal[1]][goal[0]] = EMPTY
            maze_state["path"] = astar(temp_grid, start, goal)
        redraw()

    def hide_solution() -> None:
        maze_state["path"] = None
        redraw()

    tk.Button(button_frame, text="Nouveau labyrinthe", command=regenerate).pack(
        side=tk.LEFT, padx=6
    )
    tk.Button(button_frame, text="Afficher solution", command=show_solution).pack(
        side=tk.LEFT, padx=6
    )
    tk.Button(button_frame, text="Masquer solution", command=hide_solution).pack(
        side=tk.LEFT, padx=6
    )

    redraw()
    return root


def main() -> None:
    width, height = 31, 21
    grid = carve_maze(width, height, seed=7)
    start, goal = (1, 1), (width - 2, height - 2)
    grid[start[1]][start[0]] = EMPTY
    grid[goal[1]][goal[0]] = EMPTY
    path = astar(grid, start, goal)
    grid[start[1]][start[0]] = START
    grid[goal[1]][goal[0]] = GOAL
    app = build_app(grid, path)
    app.mainloop()


if __name__ == "__main__":
    main()
