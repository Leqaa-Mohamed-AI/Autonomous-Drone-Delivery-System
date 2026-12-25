# =============================================================================
# 1. ENVIRONMENT
# =============================================================================
CLEAR = 1      # traversable, cost 1
WIND = 5      # traversable, cost 5
BUILDING = -1      # obstacle, not traversable

SIZE = 15
START = (0, 0)
GOAL = (14, 14)

DIRECTIONS = [(-1, 0), (1, 0), (0, -1), (0, 1)]   # Up, Down, Left, Right

# 15 x 15 map.   .  = Clear Sky     W = Wind Zone     # = Building
MAP_LAYOUT = [
    "....#....WW....",
    ".##.#.##.WW.##.",
    ".##...##.....#.",
    "....WW...##....",
    ".##.WW.#.##.##.",
    ".##....#.......",
    "....##.#.WWWW..",
    ".WW.##...WWWW#.",
    ".WW....#.....#.",
    ".##.##.#.##.##.",
    "....##.........",
    ".##.....WW.###.",
    ".##.###.WW.#...",
    "....#..........",
    "......WW.......",
]

_SYMBOLS = {".": CLEAR, "W": WIND, "#": BUILDING}


def create_grid():
    """Return a fresh 15 x 15 grid with the costs 1 / 5 / -1."""
    return [[_SYMBOLS[ch] for ch in row] for row in MAP_LAYOUT]


def is_free(grid, cell):
    """True if the cell is inside the grid and is not a building."""
    r, c = cell
    return 0 <= r < len(grid) and 0 <= c < len(grid[0]) and grid[r][c] != BUILDING


def neighbors(grid, cell):
    """Traversable 4-direction neighbours of a cell."""
    r, c = cell
    result = []
    for dr, dc in DIRECTIONS:
        nxt = (r + dr, c + dc)
        if is_free(grid, nxt):
            result.append(nxt)
    return result


def battery_cost(grid, path):
    """Total cost of entering every cell after the start cell."""
    return sum(grid[r][c] for r, c in path[1:])


def is_valid_path(grid, path, start, goal):
    """A path is valid if it goes start -> goal through free, adjacent cells."""
    if not path or path[0] != start or path[-1] != goal:
        return False
    if not all(is_free(grid, cell) for cell in path):
        return False
    return all(abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1
               for a, b in zip(path, path[1:]))
