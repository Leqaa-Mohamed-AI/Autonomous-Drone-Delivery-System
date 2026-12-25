import heapq


# ---------------------------------- A* Search --------------------------------
# 1. Calculate the estimated distance to the goal
def heuristic(current, goal):
    return abs(current[0] - goal[0]) + abs(current[1] - goal[1])


# 2. Get valid neighboring cells
def get_neighbors(grid, current):
    row, col = current

    directions = [
        (-1, 0),  # Up
        (1, 0),   # Down
        (0, -1),  # Left
        (0, 1)    # Right
    ]

    neighbors = []

    for dr, dc in directions:
        new_row = row + dr
        new_col = col + dc

        if (0 <= new_row < len(grid) and
            0 <= new_col < len(grid[0]) and
            grid[new_row][new_col] != -1):

            neighbors.append((new_row, new_col))

    return neighbors


# 3. Reconstruct the final path
def reconstruct_path(came_from, current):
    path = [current]

    while current in came_from:
        current = came_from[current]
        path.append(current)

    path.reverse()
    return path


# 4. A* Algorithm
def astar(grid, start, goal):

    if not grid or not grid[0]:
        return None, [], 0

    rows = len(grid)
    cols = len(grid[0])

    if (len(start) != 2 or len(goal) != 2):
        return None, [], 0

    if not (0 <= start[0] < rows and 0 <= start[1] < cols):
        return None, [], 0

    if not (0 <= goal[0] < rows and 0 <= goal[1] < cols):
        return None, [], 0

    if grid[start[0]][start[1]] == -1 or grid[goal[0]][goal[1]] == -1:
        return None, [], 0

    # Priority Queue
    open_set = []
    heapq.heappush(open_set, (heuristic(start, goal), 0, start))

    # Store the previous cell
    came_from = {}

    # Store the actual cost from the start
    g_score = {start: 0}

    # Store expanded cells
    explored_nodes = []

    # Prevent expanding the same cell again
    closed_set = set()

    while open_set:

        current_f, current_g, current = heapq.heappop(open_set)

        # Ignore outdated entries
        if current_g != g_score.get(current):
            continue

        if current in closed_set:
            continue

        closed_set.add(current)
        explored_nodes.append(current)

        # Check if we reached the goal
        if current == goal:
            path = reconstruct_path(came_from, current)
            return path, explored_nodes, len(explored_nodes)

        # Check all valid neighbors
        for neighbor in get_neighbors(grid, current):

            if neighbor in closed_set:
                continue

            # Cost of entering the neighbor cell
            move_cost = grid[neighbor[0]][neighbor[1]]

            tentative_g = g_score[current] + move_cost

            # Update if we found a cheaper path
            if tentative_g < g_score.get(neighbor, float("inf")):

                came_from[neighbor] = current
                g_score[neighbor] = tentative_g

                h_score = heuristic(neighbor, goal)
                f_score = tentative_g + h_score

                heapq.heappush(
                    open_set,
                    (f_score, tentative_g, neighbor)
                )

    # No path found
    return None, explored_nodes, len(explored_nodes)
