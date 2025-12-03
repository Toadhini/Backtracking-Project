"""
Core Analysis for Backtracking TSP Algorithm
This script collects empirical runtime data and generates comparison plots
"""

import time
import sys
import os

# Add backtracking directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backtracking'))

import matplotlib.pyplot as plt
import numpy as np
from utils import generate_network, Timer, score_tour
from tsp_solve_backtracking import greedy_tour, backtracking


def collect_backtracking_data():
    """
    Collect empirical runtime data for Backtracking TSP algorithm
    Tests with varying problem sizes (reduction=0 as per requirements)
    """
    print("Collecting empirical runtime data for Backtracking TSP...\n")
    
    # Test different problem sizes (smaller than greedy due to exponential complexity)
    # Using reduction=0 as specified in requirements
    problem_sizes = [5, 6, 7, 8, 9, 10, 11, 12, 13, 14]
    runtimes = []
    timed_out = []
    
    for n in problem_sizes:
        print(f"Testing n={n} cities...")
        
        # Generate network with reduction=0 (all edges present)
        locations, edges = generate_network(
            n,
            euclidean=True,
            reduction=0,
            normal=False,
            seed=312
        )
        
        # Time the backtracking algorithm with 60 second timeout
        timer = Timer(60)
        start_time = time.time()
        stats = backtracking(edges, timer)
        end_time = time.time()
        
        runtime = end_time - start_time
        did_timeout = timer.time_out()
        
        runtimes.append(runtime)
        timed_out.append(did_timeout)
        
        if stats:
            best_score = stats[-1].score
            status = "TIMEOUT" if did_timeout else "OK"
            print(f"  Runtime: {runtime:.6f}s, Best score: {best_score:.3f}, Solutions: {len(stats)}, Status: {status}")
        else:
            print(f"  Runtime: {runtime:.6f}s, No solution found, Status: TIMEOUT")
    
    return problem_sizes, runtimes, timed_out


def collect_greedy_data_for_comparison():
    """
    Collect greedy data with same problem sizes for comparison
    Using reduction=0 to match backtracking
    """
    print("\nCollecting Greedy data for comparison...\n")
    
    problem_sizes = [5, 6, 7, 8, 9, 10, 11, 12, 13, 14]
    runtimes = []
    
    for n in problem_sizes:
        print(f"Testing Greedy n={n} cities...")
        
        locations, edges = generate_network(
            n,
            euclidean=True,
            reduction=0,
            normal=False,
            seed=312
        )
        
        timer = Timer(60)
        start_time = time.time()
        stats = greedy_tour(edges, timer)
        end_time = time.time()
        
        runtime = end_time - start_time
        runtimes.append(runtime)
        
        if stats:
            print(f"  Runtime: {runtime:.6f}s, Best score: {stats[-1].score:.3f}")
    
    return problem_sizes, runtimes


def plot_backtracking_complexity(problem_sizes, runtimes, timed_out):
    """
    Plot backtracking complexity - theoretical vs empirical
    """
    # Filter out timed-out data points for fitting
    valid_indices = [i for i, timeout in enumerate(timed_out) if not timeout]
    
    if not valid_indices:
        print("All runs timed out - cannot generate theoretical fit")
        return
    
    valid_sizes = np.array([problem_sizes[i] for i in valid_indices])
    valid_runtimes = np.array([runtimes[i] for i in valid_indices])
    
    n_all = np.array(problem_sizes)
    
    # Theoretical complexity: O(n!) - approximate with exponential fit
    # For visualization, use e^(n*ln(n)) which approximates factorial growth
    # Scale to match data at a reference point
    if len(valid_sizes) > 0:
        ref_idx = len(valid_sizes) // 2
        ref_n = valid_sizes[ref_idx]
        ref_runtime = valid_runtimes[ref_idx]
        
        # Approximate n! as (n/e)^n * sqrt(2*pi*n) (Stirling's approximation)
        # For plotting, use simplified exponential model
        def factorial_approx(n):
            return np.exp(n * np.log(n + 1) - n)
        
        scale_factor = ref_runtime / factorial_approx(ref_n)
        theoretical = scale_factor * factorial_approx(n_all)
    
    # Create plot
    plt.figure(figsize=(10, 6))
    
    # Plot all empirical data
    plt.plot(problem_sizes, runtimes, 'bo-', label='Empirical Runtime', 
             linewidth=2, markersize=8)
    
    # Mark timed-out points
    timeout_sizes = [problem_sizes[i] for i, t in enumerate(timed_out) if t]
    timeout_runtimes = [runtimes[i] for i, t in enumerate(timed_out) if t]
    if timeout_sizes:
        plt.plot(timeout_sizes, timeout_runtimes, 'rx', label='Timed Out (60s)', 
                 markersize=12, markeredgewidth=2)
    
    # Plot theoretical line (only for valid range)
    if len(valid_sizes) > 0:
        plt.plot(problem_sizes, theoretical, 'r--', label='Theoretical O(n!)', linewidth=2)
    
    plt.xlabel('Problem Size (n cities)', fontsize=12)
    plt.ylabel('Runtime (seconds)', fontsize=12)
    plt.title('Backtracking TSP: Theoretical vs Empirical Time Complexity', 
              fontsize=14, fontweight='bold')
    plt.legend(fontsize=11)
    plt.grid(True, alpha=0.3)
    
    plt.yscale('log')
    
    plt.tight_layout()
    plt.savefig('backtracking_tsp_complexity_comparison.png', dpi=300)
    print("\nPlot saved as 'backtracking_tsp_complexity_comparison.png'")
    plt.close()


def plot_greedy_vs_backtracking(sizes, greedy_times, backtracking_times):
    """
    Create comparison plot of Greedy vs Backtracking
    """
    plt.figure(figsize=(10, 6))
    
    plt.plot(sizes, greedy_times, 'go-', label='Greedy O(n³)', 
             linewidth=2, markersize=8)
    plt.plot(sizes, backtracking_times, 'bo-', label='Backtracking O(n!)', 
             linewidth=2, markersize=8)
    
    plt.xlabel('Problem Size (n cities)', fontsize=12)
    plt.ylabel('Runtime (seconds)', fontsize=12)
    plt.title('Greedy vs Backtracking TSP Runtime Comparison', 
              fontsize=14, fontweight='bold')
    plt.legend(fontsize=11)
    plt.grid(True, alpha=0.3)
    
    plt.yscale('log')
    
    plt.tight_layout()
    plt.savefig('greedy_vs_backtracking_comparison.png', dpi=300)
    print("Plot saved as 'greedy_vs_backtracking_comparison.png'")
    plt.close()


def generate_core_report(bt_sizes, bt_times, bt_timed_out, greedy_sizes, greedy_times):
    """
    Generate Core section analysis data
    """
    report = """
# Core Analysis Data

## Backtracking Empirical Data

| N   | reduction | time (ms) | Status    |
|-----|-----------|-----------|-----------|
"""
    
    for n, t, timeout in zip(bt_sizes, bt_times, bt_timed_out):
        time_ms = t * 1000  # Convert to milliseconds
        status = "Timeout" if timeout else "OK"
        report += f"| {n:<3} | 0         | {time_ms:<9.3f} | {status:<9} |\n"
    
    report += """

## Greedy vs Backtracking Comparison

### Key Observations:

1. **Complexity Difference**: 
   - Greedy: O(n³) - polynomial growth
   - Backtracking: O(n!) - factorial/exponential growth

2. **Runtime Scaling**:
   - Greedy remains fast even for larger problems
   - Backtracking grows exponentially, timing out around n=12-14

3. **Solution Quality**:
   - Greedy: Fast heuristic, may not find optimal solution
   - Backtracking: Exhaustive search, finds optimal solution (if doesn't timeout)

4. **Practical Use**:
   - Greedy: Suitable for large problems where speed is critical
   - Backtracking: Only practical for small problems (n < 15) where optimal solution is required

"""
    
    return report


def main():
    print("=" * 70)
    print("CORE ANALYSIS: BACKTRACKING TSP")
    print("=" * 70)
    print()
    
    # Collect backtracking data
    bt_sizes, bt_times, bt_timed_out = collect_backtracking_data()
    
    # Collect greedy data for comparison
    greedy_sizes, greedy_times = collect_greedy_data_for_comparison()
    
    print("\n" + "=" * 70)
    print("Generating plots...")
    print("=" * 70)
    
    # Generate plots
    plot_backtracking_complexity(bt_sizes, bt_times, bt_timed_out)
    plot_greedy_vs_backtracking(bt_sizes, greedy_times, bt_times)
    
    print("\n" + "=" * 70)
    print("Generating analysis report...")
    print("=" * 70)
    
    # Generate report
    report = generate_core_report(bt_sizes, bt_times, bt_timed_out, greedy_sizes, greedy_times)
    
    with open('core_analysis_data.md', 'w') as f:
        f.write(report)
    
    print("\nReport saved as 'core_analysis_data.md'")
    print("\n" + "=" * 70)
    print("CORE ANALYSIS COMPLETE!")
    print("=" * 70)


if __name__ == "__main__":
    main()
