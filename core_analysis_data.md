
# Core Analysis Data

## Backtracking Empirical Data

| N   | reduction | time (ms) | Status    |
|-----|-----------|-----------|-----------|
| 5   | 0         | 0.057     | OK        |
| 6   | 0         | 0.221     | OK        |
| 7   | 0         | 1.272     | OK        |
| 8   | 0         | 9.414     | OK        |
| 9   | 0         | 79.898    | OK        |
| 10  | 0         | 715.674   | OK        |
| 11  | 0         | 7556.783  | OK        |
| 12  | 0         | 60000.019 | Timeout   |
| 13  | 0         | 60000.011 | Timeout   |
| 14  | 0         | 60000.024 | Timeout   |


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

