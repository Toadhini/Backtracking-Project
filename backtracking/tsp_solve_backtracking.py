import math
import random

from utils import Tour, SolutionStats, Timer, score_tour, score_partial_tour, Solver
from cuttree import CutTree


def random_tour(edges: list[list[float]], timer: Timer) -> list[SolutionStats]:
    stats = []
    n_nodes_expanded = 0
    n_nodes_pruned = 0
    cut_tree = CutTree(len(edges))

    while True:
        if timer.time_out():
            return stats

        tour = random.sample(list(range(len(edges))), len(edges))
        n_nodes_expanded += 1

        cost = score_tour(tour, edges)
        if math.isinf(cost):
            n_nodes_pruned += 1
            cut_tree.cut(tour)
            continue

        if stats and cost > stats[-1].score:
            n_nodes_pruned += 1
            cut_tree.cut(tour)
            continue

        stats.append(SolutionStats(
            tour=tour,
            score=cost,
            time=timer.time(),
            max_queue_size=1,
            n_nodes_expanded=n_nodes_expanded,
            n_nodes_pruned=n_nodes_pruned,
            n_leaves_covered=cut_tree.n_leaves_cut(),
            fraction_leaves_covered=cut_tree.fraction_leaves_covered()
        ))

    if not stats:
        return [SolutionStats(
            [],
            math.inf,
            timer.time(),
            1,
            n_nodes_expanded,
            n_nodes_pruned,
            cut_tree.n_leaves_cut(),
            cut_tree.fraction_leaves_covered()
        )]


def greedy_tour(edges: list[list[float]], timer: Timer) -> list[SolutionStats]:
    """
    Greedy TSP algorithm that tries starting from each city.
    
    Time Complexity: O(n^2) for each starting city, O(n^3) overall
    Space Complexity: O(n) for storing the tour and visited set
    
    :param edges: n x n adjacency matrix where edges[i][j] is the cost from city i to city j
    :param timer: Timer object to check for timeout
    :return: List of SolutionStats for each improving solution found
    """
    stats = []  # Store increasingly better solutions
    n = len(edges)  # Number of cities
    
    # Try each city as a starting point (0, 1, 2, ...)
    for start_city in range(n):
        # Check if timer has expired
        if timer.time_out():
            break
        
        # Build a tour starting from start_city using greedy strategy
        tour = [start_city]  # Current partial tour
        visited = {start_city}  # Set of visited cities for O(1) lookup
        
        # Greedily add cities until tour is complete or we hit a dead-end
        while len(tour) < n:
            current_city = tour[-1]  # Last city in current tour
            
            # Find the cheapest unvisited city from current_city
            min_cost = math.inf
            next_city = None
            
            # Check all possible next cities
            for city in range(n):
                if city not in visited and edges[current_city][city] < min_cost:
                    min_cost = edges[current_city][city]
                    next_city = city
            
            # If no valid next city found (dead-end), this starting city fails
            if next_city is None or math.isinf(min_cost):
                break
            
            # Add the next city to the tour
            tour.append(next_city)
            visited.add(next_city)
        
        # Check if we found a complete tour (visited all cities)
        if len(tour) != n:
            continue  # Dead-end reached, try next starting city
        
        # Calculate the total cost of this tour
        cost = score_tour(tour, edges)
        
        # Check if tour is valid (no infinite edges)
        if math.isinf(cost):
            continue  # Invalid tour, try next starting city
        
        # Only add this solution if it's better than the previous best
        # or if it's the first valid solution found
        if not stats or cost < stats[-1].score:
            stats.append(SolutionStats(
                tour=tour,
                score=cost,
                time=timer.time(),
                max_queue_size=0,  # Placeholder for baseline
                n_nodes_expanded=0,  # Placeholder for baseline
                n_nodes_pruned=0,  # Placeholder for baseline
                n_leaves_covered=0,  # Placeholder for baseline
                fraction_leaves_covered=0.0  # Placeholder for baseline
            ))
    
    # If no valid solutions found, return empty list
    return stats


def backtracking(edges: list[list[float]], timer: Timer) -> list[SolutionStats]:
    """
    Backtracking DFS TSP algorithm starting at city 0.
    
    Time Complexity: O(n!) - explores all possible permutations in worst case
    Space Complexity: O(n^2) - stack can contain O(n!) paths, each of length O(n)
    
    :param edges: n x n adjacency matrix where edges[i][j] is the cost from city i to city j
    :param timer: Timer object to check for timeout
    :return: List of SolutionStats for each improving solution found
    """
    stats = []  # Store increasingly better solutions
    n = len(edges)  # Number of cities
    
    # Stack stores partial paths as lists of city indices
    # Start with a path containing only city 0
    stack = [[0]]
    max_stack_size = 1  # Track maximum stack size for analysis
    
    # DFS exploration
    while stack and not timer.time_out():
        # Pop a partial path from the stack
        path = stack.pop()
        
        # Check if this is a complete tour (visited all cities)
        if len(path) == n:
            # Complete tour - calculate cost including return to city 0
            cost = score_tour(path, edges)
            
            # Only keep solutions with valid (non-infinite) cost
            if not math.isinf(cost):
                # Add solution if it's the first or better than the previous best
                if not stats or cost < stats[-1].score:
                    stats.append(SolutionStats(
                        tour=path,
                        score=cost,
                        time=timer.time(),
                        max_queue_size=max_stack_size,
                        n_nodes_expanded=0,  # Placeholder for core
                        n_nodes_pruned=0,  # Placeholder for core
                        n_leaves_covered=0,  # Placeholder for core
                        fraction_leaves_covered=0.0  # Placeholder for core
                    ))
        else:
            # Partial path - expand to all possible next cities
            current_city = path[-1]  # Last city in the path
            visited = set(path)  # Cities already in the path
            
            # Try adding each unvisited city
            for next_city in range(n):
                if next_city not in visited:
                    # Check if edge from current_city to next_city exists
                    if not math.isinf(edges[current_city][next_city]):
                        # Create new path with next_city added
                        new_path = path + [next_city]
                        stack.append(new_path)
            
            # Update max stack size
            max_stack_size = max(max_stack_size, len(stack))
    
    # Return the list of improving solutions found
    return stats

def backtracking_bssf(edges: list[list[float]], timer: Timer) -> list[SolutionStats]:
    """
    BSSF Backtracking TSP algorithm with greedy initialization and aggressive pruning.
    
    Time Complexity: O(n!) worst case, but typically much faster due to pruning
    Space Complexity: O(n!) worst case
    
    Key differences from basic backtracking:
    1. Initializes BSSF with greedy solution
    2. Prunes partial paths whose cost already exceeds BSSF
    
    :param edges: n x n adjacency matrix where edges[i][j] is the cost from city i to city j
    :param timer: Timer object to check for timeout
    :return: List of SolutionStats for each improving solution found
    """
    stats = []  # Store increasingly better solutions
    n = len(edges)  # Number of cities
    
    # Initialize BSSF with greedy solution
    greedy_stats = greedy_tour(edges, timer)
    
    # If greedy found a solution, use it as initial BSSF
    if greedy_stats:
        stats.extend(greedy_stats)
        bssf = stats[-1].score  # Best score so far from greedy
    else:
        bssf = math.inf  # No greedy solution found (rare)
    
    # Check if we've already timed out from greedy
    if timer.time_out():
        return stats
    
    # Stack stores partial paths as lists of city indices
    stack = [[0]]
    max_stack_size = 1
    n_nodes_pruned = 0  # Track how many nodes we pruned
    
    # DFS exploration with BSSF pruning
    while stack and not timer.time_out():
        # Pop a partial path from the stack
        path = stack.pop()
        
        # Check if this is a complete tour (visited all cities)
        if len(path) == n:
            # Complete tour - calculate cost including return to city 0
            cost = score_tour(path, edges)
            
            # Only keep solutions that are valid and better than BSSF
            if not math.isinf(cost) and cost < bssf:
                # Found a better solution - update BSSF
                bssf = cost
                stats.append(SolutionStats(
                    tour=path,
                    score=cost,
                    time=timer.time(),
                    max_queue_size=max_stack_size,
                    n_nodes_expanded=0,  # Placeholder for stretch 1
                    n_nodes_pruned=n_nodes_pruned,  # Track pruned nodes
                    n_leaves_covered=0,  # Placeholder for stretch 1
                    fraction_leaves_covered=0.0  # Placeholder for stretch 1
                ))
        else:
            # Partial path - check if we should prune
            # Calculate cost of partial path so far
            partial_cost = score_partial_tour(path, edges)
            
            # BSSF Pruning: If partial cost already exceeds BSSF, don't explore further
            if partial_cost >= bssf:
                n_nodes_pruned += 1
                continue  # Prune this branch
            
            # Expand to all possible next cities
            current_city = path[-1]
            visited = set(path)
            
            # Try adding each unvisited city
            for next_city in range(n):
                if next_city not in visited:
                    # Check if edge exists
                    edge_cost = edges[current_city][next_city]
                    if not math.isinf(edge_cost):
                        # Additional pruning: check if adding this edge would exceed BSSF
                        if partial_cost + edge_cost < bssf:
                            # Still promising - add to stack
                            new_path = path + [next_city]
                            stack.append(new_path)
                        else:
                            # Would exceed BSSF even with just one more edge
                            n_nodes_pruned += 1
            
            # Update max stack size
            max_stack_size = max(max_stack_size, len(stack))
    
    # Return the list of improving solutions found
    return stats

