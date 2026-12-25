# ---------------------------- Depth-First Search -----------------------------
def dfs(grid, start, goal):
    rows, cols = len(grid), len(grid[0])
    moves = [(-1, 0), (1, 0), (0, -1), (0, 1)]

    stack = [(start, None)]
    visited = []
    parent = {}

    while stack:
        node, came_from = stack.pop()
        if node in visited:
            continue
        visited.append(node)
        parent[node] = came_from

        if node == goal:
            path = []
            while node is not None:
                path.append(node)
                node = parent[node]
            return path[::-1], visited, len(visited)

        r, c = node
        for dr, dc in moves:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != -1 and (nr, nc) not in visited:
                stack.append(((nr, nc), node))

    return None, visited, len(visited)
