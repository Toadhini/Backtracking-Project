"""
Stretch 1 Analysis for BSSF Backtracking TSP
- Demonstrates BSSF superiority over basic backtracking
- Creates time vs solution cost plots for all 4 algorithms
"""

import time
import sys
import os

# Add backtracking directory to path
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'backtracking'))

import matplotlib.pyplot as plt
from utils import generate_network, Timer, score_tour
from tsp_solve_backtracking import greedy_tour, backtracking, backtracking_bssf, random_tour


def demonstrate_bssf_superiority():
    """
    Find and demonstrate a case where BSSF backtracking beats basic backtracking
    """
    print("=" * 70)
    print("DEMONSTRATING BSSF SUPERIORITY")
    print("=" * 70)
    print()
    
    # Try different seeds and sizes to find a good demonstration
    # Using size around 12-15 to show meaningful difference
    test_cases = [
        (12, 0, 312),
        (13, 0, 42),
        (14, 0, 100),
        (12, 0, 555),
        (13, 0.1, 200),
    ]
    
    best_demo = None
    best_improvement = 0
    
    for n, reduction, seed in test_cases:
        print(f"Testing n={n}, reduction={reduction}, seed={seed}...")
        
        locations, edges = generate_network(
            n,
            euclidean=True,
            reduction=reduction,
            normal=False,
            seed=seed
        )
        
        # Run basic backtracking
        bt_timer = Timer(30)
        bt_stats = backtracking(edges, bt_timer)
        bt_runtime = bt_timer.time()
        bt_score = bt_stats[-1].score if bt_stats else float('inf')
        bt_timeout = bt_timer.time_out()
        
        # Run BSSF backtracking
        bssf_timer = Timer(30)
        bssf_stats = backtracking_bssf(edges, bssf_timer)
        bssf_runtime = bssf_timer.time()
        bssf_score = bssf_stats[-1].score if bssf_stats else float('inf')
        bssf_timeout = bssf_timer.time_out()
        
        # Calculate improvement
        if bt_score != float('inf') and bssf_score != float('inf'):
            score_improvement = ((bt_score - bssf_score) / bt_score) * 100 if bt_score > bssf_score else 0
            time_improvement = ((bt_runtime - bssf_runtime) / bt_runtime) * 100 if bt_runtime > bssf_runtime else 0
            
            # Combined metric: prefer better scores, but also faster times
            combined_improvement = score_improvement + (time_improvement * 0.5)
            
            print(f"  Basic BT: score={bt_score:.3f}, time={bt_runtime:.3f}s, timeout={bt_timeout}")
            print(f"  BSSF BT:  score={bssf_score:.3f}, time={bssf_runtime:.3f}s, timeout={bssf_timeout}")
            print(f"  Improvement: {score_improvement:.1f}% better score, {time_improvement:.1f}% faster")
            print()
            
            if combined_improvement > best_improvement:
                best_improvement = combined_improvement
                best_demo = {
                    'n': n,
                    'reduction': reduction,
                    'seed': seed,
                    'bt_score': bt_score,
                    'bt_runtime': bt_runtime,
                    'bt_timeout': bt_timeout,
                    'bt_solutions': len(bt_stats),
                    'bssf_score': bssf_score,
                    'bssf_runtime': bssf_runtime,
                    'bssf_timeout': bssf_timeout,
                    'bssf_solutions': len(bssf_stats),
                    'score_improvement': score_improvement,
                    'time_improvement': time_improvement
                }
    
    if best_demo:
        print("\n" + "=" * 70)
        print("BEST DEMONSTRATION FOUND")
        print("=" * 70)
        print(f"Problem Size: {best_demo['n']} cities")
        print(f"Reduction: {best_demo['reduction']}")
        print(f"Seed: {best_demo['seed']}")
        print()
        print("Basic Backtracking:")
        print(f"  Final Score: {best_demo['bt_score']:.3f}")
        print(f"  Runtime: {best_demo['bt_runtime']:.3f}s")
        print(f"  Solutions Found: {best_demo['bt_solutions']}")
        print(f"  Timeout: {best_demo['bt_timeout']}")
        print()
        print("BSSF Backtracking:")
        print(f"  Final Score: {best_demo['bssf_score']:.3f}")
        print(f"  Runtime: {best_demo['bssf_runtime']:.3f}s")
        print(f"  Solutions Found: {best_demo['bssf_solutions']}")
        print(f"  Timeout: {best_demo['bssf_timeout']}")
        print()
        print(f"BSSF is {best_demo['score_improvement']:.1f}% better in score")
        print(f"BSSF is {best_demo['time_improvement']:.1f}% faster")
        print("=" * 70)
    
    return best_demo


def create_time_vs_cost_plots():
    """
    Create time vs solution cost plots for all 4 algorithms
    """
    print("\n" + "=" * 70)
    print("CREATING TIME VS SOLUTION COST PLOTS")
    print("=" * 70)
    print()
    
    # Use a size that gives meaningful results (per requirements: 15-30)
    # Start with smaller size and adjust if needed
    n = 18
    reduction = 0.2
    seed = 312
    timeout = 30
    
    print(f"Problem: n={n} cities, reduction={reduction}, seed={seed}, timeout={timeout}s")
    print()
    
    locations, edges = generate_network(
        n,
        euclidean=True,
        reduction=reduction,
        normal=False,
        seed=seed
    )
    
    # Run all 4 algorithms
    algorithms = {}
    
    # Greedy
    print("Running Greedy...")
    greedy_timer = Timer(timeout)
    greedy_stats = greedy_tour(edges, greedy_timer)
    algorithms['Greedy'] = greedy_stats
    print(f"  Completed: {len(greedy_stats)} solutions, final score: {greedy_stats[-1].score if greedy_stats else 'N/A':.3f}")
    
    # Basic Backtracking
    print("Running Basic Backtracking...")
    bt_timer = Timer(timeout)
    bt_stats = backtracking(edges, bt_timer)
    algorithms['Backtracking'] = bt_stats
    print(f"  Completed: {len(bt_stats)} solutions, final score: {bt_stats[-1].score if bt_stats else 'N/A':.3f}")
    
    # BSSF Backtracking
    print("Running BSSF Backtracking...")
    bssf_timer = Timer(timeout)
    bssf_stats = backtracking_bssf(edges, bssf_timer)
    algorithms['BSSF Backtracking'] = bssf_stats
    print(f"  Completed: {len(bssf_stats)} solutions, final score: {bssf_stats[-1].score if bssf_stats else 'N/A':.3f}")
    
    # Random
    print("Running Random...")
    random_timer = Timer(timeout)
    random_stats = random_tour(edges, random_timer)
    algorithms['Random'] = random_stats
    print(f"  Completed: {len(random_stats)} solutions, final score: {random_stats[-1].score if random_stats else 'N/A':.3f}")
    
    # Create plot
    plt.figure(figsize=(12, 8))
    
    colors = {
        'Greedy': 'green',
        'Backtracking': 'blue',
        'BSSF Backtracking': 'red',
        'Random': 'orange'
    }
    
    markers = {
        'Greedy': 'o',
        'Backtracking': 's',
        'BSSF Backtracking': '^',
        'Random': 'x'
    }
    
    for name, stats in algorithms.items():
        if stats:
            times = [s.time for s in stats]
            scores = [s.score for s in stats]
            plt.plot(times, scores, 
                    color=colors[name], 
                    marker=markers[name],
                    label=name, 
                    linewidth=2,
                    markersize=8,
                    alpha=0.7)
    
    plt.xlabel('Time (seconds)', fontsize=12)
    plt.ylabel('Solution Cost', fontsize=12)
    plt.title(f'Time vs Solution Cost Comparison (n={n}, reduction={reduction})', 
             fontsize=14, fontweight='bold')
    plt.legend(fontsize=11, loc='upper right')
    plt.grid(True, alpha=0.3)
    
    # Set reasonable y-axis limits
    all_scores = []
    for stats in algorithms.values():
        if stats:
            all_scores.extend([s.score for s in stats])
    if all_scores:
        min_score = min(all_scores)
        max_score = max(all_scores)
        plt.ylim(min_score * 0.95, max_score * 1.05)
    
    plt.tight_layout()
    plt.savefig('time_vs_cost_comparison.png', dpi=300)
    print("\nPlot saved as 'time_vs_cost_comparison.png'")
    plt.close()
    
    return algorithms, n, reduction, seed


def generate_stretch1_report(demo, algorithms, n, reduction, seed):
    """
    Generate report data for Stretch 1
    """
    report = f"""
# Stretch 1 Analysis Data

## BSSF Demonstration

**Problem Configuration:**
- Problem Size: {demo['n']} cities
- Reduction: {demo['reduction']}
- Seed: {demo['seed']}
- Timeout: 30 seconds

**Results:**

| Algorithm | Final Score | Runtime (s) | Solutions Found | Timeout |
|-----------|-------------|-------------|-----------------|---------|
| Basic Backtracking | {demo['bt_score']:.3f} | {demo['bt_runtime']:.3f} | {demo['bt_solutions']} | {demo['bt_timeout']} |
| BSSF Backtracking | {demo['bssf_score']:.3f} | {demo['bssf_runtime']:.3f} | {demo['bssf_solutions']} | {demo['bssf_timeout']} |

**Improvements:**
- Score: BSSF is {demo['score_improvement']:.1f}% better
- Runtime: BSSF is {demo['time_improvement']:.1f}% faster

## Time vs Cost Plot Data

**Configuration:** n={n}, reduction={reduction}, seed={seed}

**Algorithm Performance:**
"""
    
    for name, stats in algorithms.items():
        if stats:
            report += f"\n### {name}\n"
            report += f"- Solutions found: {len(stats)}\n"
            report += f"- Final score: {stats[-1].score:.3f}\n"
            report += f"- Final time: {stats[-1].time:.3f}s\n"
    
    return report


def main():
    print("=" * 70)
    print("STRETCH 1 ANALYSIS")
    print("=" * 70)
    print()
    
    # Demonstrate BSSF superiority
    demo = demonstrate_bssf_superiority()
    
    # Create time vs cost plots
    algorithms, n, reduction, seed = create_time_vs_cost_plots()
    
    # Generate report
    print("\n" + "=" * 70)
    print("Generating analysis report...")
    print("=" * 70)
    
    report = generate_stretch1_report(demo, algorithms, n, reduction, seed)
    
    with open('stretch1_analysis_data.md', 'w') as f:
        f.write(report)
    
    print("\nReport saved as 'stretch1_analysis_data.md'")
    print("\n" + "=" * 70)
    print("STRETCH 1 ANALYSIS COMPLETE!")
    print("=" * 70)


if __name__ == "__main__":
    main()
