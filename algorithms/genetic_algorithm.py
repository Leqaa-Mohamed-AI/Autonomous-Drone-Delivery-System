import random

from environment import is_free, is_valid_path, neighbors


# ----------------------------- Genetic Algorithm -----------------------------
"""Genetic Algorithm for drone pathfinding.

Chromosome: a list of adjacent (row, column) cells beginning at the start.
"""

POPULATION_SIZE = 80
MAX_GENERATIONS = 200
STALL_LIMIT = 40        # stop after this many generations without improvement
TOURNAMENT_SIZE = 3
CROSSOVER_RATE = 0.85
MUTATION_RATE = 0.4
ELITE_COUNT = 4
SEED = 42


def manhattan(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1])


def random_path(grid, source, target, rng, stats):
    """Randomized depth-first walk with backtracking (loop-free, avoids buildings).

    Moves toward the target and into cheap cells are preferred, but the random
    noise keeps the population diverse. Returns None if target is unreachable.
    """
    greed = rng.uniform(0.0, 2.0)  # each walk has a different personality
    stack, visited = [source], {source}
    stats["explored"].add(source)
    while stack:
        current = stack[-1]
        if current == target:
            return stack
        stats["expanded"] += 1
        options = [n for n in neighbors(grid, current) if n not in visited]
        if not options:
            stack.pop()  # dead end: go back
            continue
        step = min(options, key=lambda n: greed * (manhattan(n, target)
                   + 0.3 * grid[n[0]][n[1]]) + 2 * rng.random())
        visited.add(step)
        stats["explored"].add(step)
        stack.append(step)
    return None


def remove_loops(path):
    """Cut out any section that returns to an already visited cell."""
    result, position = [], {}
    for cell in path:
        if cell in position:
            for removed in result[position[cell] + 1:]:
                del position[removed]
            del result[position[cell] + 1:]
        else:
            position[cell] = len(result)
            result.append(cell)
    return result


def fitness(grid, path, goal):
    """Higher is better: F = 1000 / (1 + penalty).

    penalty = battery + 0.5*length + 1000*invalid + 2*loops
              + (0 if goal reached else 5000 + 100*distance_to_goal)
    """
    invalid = sum(not is_free(grid, cell) for cell in path)
    invalid += sum(manhattan(a, b) != 1 for a, b in zip(path, path[1:]))
    loops = len(path) - len(set(path))
    battery = sum(grid[r][c] for r, c in path[1:] if is_free(grid, (r, c)))
    penalty = battery + 0.5 * (len(path) - 1) + 1000 * invalid + 2 * loops
    if path[-1] != goal:
        penalty += 5000 + 100 * manhattan(path[-1], goal)
    return 1000 / (1 + penalty)


def tournament_selection(scored, rng):
    """Pick a few random individuals and return the fittest one."""
    return max(rng.sample(scored, TOURNAMENT_SIZE), key=lambda item: item[0])[1]


def crossover(parent_a, parent_b, rng):
    """Join parent A's beginning to parent B's ending at a shared cell."""
    index_b = {cell: i for i, cell in enumerate(parent_b)}
    common = [(i, index_b[cell]) for i, cell in enumerate(parent_a[1:-1], 1)
              if cell in index_b]
    if not common:
        return parent_a[:]
    i, j = rng.choice(common)
    return remove_loops(parent_a[:i] + parent_b[j:])


def mutate(grid, path, rng, stats):
    """Replace a random segment with a newly explored detour."""
    if len(path) < 3:
        return path
    i = rng.randrange(len(path) - 2)
    j = rng.randrange(i + 2, min(len(path), i + 15))
    segment = random_path(grid, path[i], path[j], rng, stats)
    return remove_loops(path[:i] + segment + path[j + 1:])


def genetic_algorithm(grid, start, goal, seed=SEED):
    rng = random.Random(seed)
    stats = {"explored": set(), "expanded": 0}

    def result(path):
        return {"path": path,
                "explored_nodes": sorted(stats["explored"]),
                "nodes_expanded": stats["expanded"]}

    if not is_free(grid, start) or not is_free(grid, goal):
        return result(None)

    # Initial population
    population = []
    for _ in range(POPULATION_SIZE):
        path = random_path(grid, start, goal, rng, stats)
        if path is None:  # goal is unreachable
            return result(None)
        population.append(path)

    best, best_score, stall = None, 0.0, 0
    for _ in range(MAX_GENERATIONS):
        scored = sorted(((fitness(grid, p, goal), p) for p in population),
                        key=lambda item: item[0], reverse=True)
        if scored[0][0] > best_score:
            best_score, best = scored[0]
            stall = 0
        else:
            stall += 1
        if stall >= STALL_LIMIT and is_valid_path(grid, best, start, goal):
            break

        next_population = [p for _, p in scored[:ELITE_COUNT]]  # elitism
        while len(next_population) < POPULATION_SIZE:
            child = tournament_selection(scored, rng)
            if rng.random() < CROSSOVER_RATE:
                child = crossover(child, tournament_selection(scored, rng), rng)
            if rng.random() < MUTATION_RATE:
                child = mutate(grid, child, rng, stats)
            next_population.append(child)
        population = next_population

    # Independent final validation
    return result(best if is_valid_path(grid, best, start, goal) else None)


def genetic_adapter(grid, start, goal, seed=SEED):
    output = genetic_algorithm(grid, start, goal, seed)
    return output["path"], output["explored_nodes"], output["nodes_expanded"]
