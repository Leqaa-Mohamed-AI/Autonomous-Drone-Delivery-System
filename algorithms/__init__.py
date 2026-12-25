from .astar import astar
from .dfs import dfs
from .genetic_algorithm import genetic_adapter
from .greedy_best_first_search import greedy_best_first_search
from .ucs import ucs

ALGORITHMS = {
    "Greedy Best-First Search": greedy_best_first_search,
    "Uniform Cost Search (UCS)": ucs,
    "Depth-First Search (DFS)": dfs,
    "A* Search": astar,
    "Genetic Algorithm": genetic_adapter,
}
