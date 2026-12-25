import heapq


# ------------------------- Uniform Cost Search (UCS) -------------------------
def ucs(grid, start, goal):
    rows, cols = len(grid), len(grid[0])
    queue = [(0, start)]              # (cost, node)
    cost_so_far = {start: 0}
    parent = {start: None}
    explored = []

    while queue:
        cost, node = heapq.heappop(queue)
        if node in explored:
            continue
        explored.append(node)

        if node == goal:
            path = []
            while node is not None:
                path.append(node)
                node = parent[node]
            return path[::-1], explored, len(explored)

        r, c = node
        for dr, dc in [(-1, 0), (1, 0), (0, -1), (0, 1)]:
            nr, nc = r + dr, c + dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc] != -1:
                new_cost = cost + grid[nr][nc]
                if (nr, nc) not in cost_so_far or new_cost < cost_so_far[(nr, nc)]:
                    cost_so_far[(nr, nc)] = new_cost
                    parent[(nr, nc)] = node
                    heapq.heappush(queue, (new_cost, (nr, nc)))

    return None, explored, len(explored)
