from environment import BUILDING, DIRECTIONS


# --------------------------- Greedy Best-First Search ------------------------
def greedy_best_first_search(grid, start, goal):

    def heuristic(position):
        row, col = position
        goal_row, goal_col = goal

        return abs(row - goal_row) + abs(col - goal_col)

    frontier = [start]
    explored = []
    visited = {start}
    parent = {}

    while frontier:

        current = min(frontier, key=heuristic)
        frontier.remove(current)

        explored.append(current)

        if current == goal:

            path = [goal]

            while path[-1] != start:
                path.append(parent[path[-1]])

            path.reverse()

            return path, explored, len(explored)

        row, col = current

        for dr, dc in DIRECTIONS:

            new_row = row + dr
            new_col = col + dc

            if (0 <= new_row < len(grid) and
                0 <= new_col < len(grid[0])):

                neighbor = (new_row, new_col)

                if (grid[new_row][new_col] != BUILDING and
                    neighbor not in visited):

                    visited.add(neighbor)

                    parent[neighbor] = current

                    frontier.append(neighbor)

    return None, explored, len(explored)
