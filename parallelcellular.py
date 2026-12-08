import random
import math
from concurrent.futures import ThreadPoolExecutor

# ==========================================
# 1. DEFINE THE PROBLEM (Locations & Costs)
# ==========================================
# Depot is index 0; Customers are indices 1 to 10 (x, y coordinates)
LOCATIONS = {
    0: (50, 50),  # Central Warehouse (Depot)
    1: (10, 20), 2: (15, 80), 3: (30, 40), 4: (40, 90), 5: (60, 15),
    6: (75, 85), 7: (85, 30), 8: (90, 70), 9: (25, 10), 10: (70, 50)
}
DEMANDS = {1: 2, 2: 3, 3: 1, 4: 4, 5: 2, 6: 3, 7: 2, 8: 3, 9: 1, 10: 2}
NUM_TRUCKS = 3
TRUCK_CAPACITY = 10

def distance(loc1, loc2):
    x1, y1 = LOCATIONS[loc1]
    x2, y2 = LOCATIONS[loc2]
    return math.hypot(x2 - x1, y2 - y1)

def calculate_cost(route_plan):
    """Calculates total distance traveled by all trucks + penalty for overload."""
    total_dist = 0.0
    penalty = 0.0
    for route in route_plan:
        if not route:
            continue
        # Calculate weight carried by this truck
        load = sum(DEMANDS[cust] for cust in route)
        if load > TRUCK_CAPACITY:
            penalty += (load - TRUCK_CAPACITY) * 500.0
        
        # Distance from Depot -> first customer -> ... -> last customer -> Depot
        full_path = [0] + route + [0]
        for i in range(len(full_path) - 1):
            total_dist += distance(full_path[i], full_path[i + 1])
            
    return total_dist + penalty

# ==========================================
# HELPER FUNCTIONS FOR ROUTES & NEIGHBORS
# ==========================================
def create_random_plan():
    customers = list(range(1, len(LOCATIONS)))
    random.shuffle(customers)
    # Split customers randomly across the available trucks
    splits = sorted(random.sample(range(1, len(customers)), NUM_TRUCKS - 1))
    plan = []
    prev = 0
    for s in splits:
        plan.append(customers[prev:s])
        prev = s
    plan.append(customers[prev:])
    return plan

def crossover_and_mutate(plan_a, plan_b):
    """Blends stop order from a better neighbor and applies a small local swap."""
    flat_a = [c for route in plan_a for c in route]
    flat_b = [c for route in plan_b for c in route]
    
    # Ordered crossover on the flat customer sequence
    cut = random.randint(1, len(flat_a) - 2)
    child_flat = flat_a[:cut] + [c for c in flat_b if c not in flat_a[:cut]]
    
    # Small local mutation: swap two random customers
    if random.random() < 0.5:
        i, j = random.sample(range(len(child_flat)), 2)
        child_flat[i], child_flat[j] = child_flat[j], child_flat[i]
        
    # Re-partition into truck routes matching plan_a's route lengths
    new_plan = []
    idx = 0
    for route in plan_a:
        length = len(route)
        new_plan.append(child_flat[idx:idx + length])
        idx += length
    return new_plan

def get_moore_neighbors(grid, r, c, rows, cols):
    neighbors = []
    for dr in [-1, 0, 1]:
        for dc in [-1, 0, 1]:
            if dr == 0 and dc == 0:
                continue
            nr, nc = (r + dr) % rows, (c + dc) % cols  # Wrap-around toroidal grid
            neighbors.append(grid[nr][nc])
    return neighbors

# ==========================================
# MAIN PARALLEL CELLULAR ALGORITHM
# ==========================================
def run_parallel_cellular_vrp():
    # 2. Initialize Parameters
    ROWS, COLS = 6, 6  # 36 parallel cells
    MAX_ITERATIONS = 150

    # 3. Initialize Population
    grid = [[{"plan": create_random_plan(), "cost": float("inf")} for _ in range(COLS)] for _ in range(ROWS)]

    # 4. Initial Fitness Evaluation
    for r in range(ROWS):
        for c in range(COLS):
            grid[r][c]["cost"] = calculate_cost(grid[r][c]["plan"])

    # Function executed by each cell in parallel
    def update_single_cell(coords):
        r, c = coords
        current_cell = grid[r][c]
        neighbors = get_moore_neighbors(grid, r, c, ROWS, COLS)
        best_neighbor = min(neighbors, key=lambda x: x["cost"])

        # 5. Update State using best neighbor's information
        if best_neighbor["cost"] < current_cell["cost"]:
            candidate_plan = crossover_and_mutate(current_cell["plan"], best_neighbor["plan"])
        else:
            candidate_plan = crossover_and_mutate(current_cell["plan"], current_cell["plan"])

        candidate_cost = calculate_cost(candidate_plan)
        if candidate_cost < current_cell["cost"]:
            return {"plan": candidate_plan, "cost": candidate_cost}
        return current_cell

    # 6. Iterate across generations in parallel
    all_coords = [(r, c) for r in range(ROWS) for c in range(COLS)]
    with ThreadPoolExecutor(max_workers=8) as executor:
        for iteration in range(1, MAX_ITERATIONS + 1):
            updated_cells = list(executor.map(update_single_cell, all_coords))
            # Rebuild grid for the next iteration
            idx = 0
            for r in range(ROWS):
                for c in range(COLS):
                    grid[r][c] = updated_cells[idx]
                    idx += 1

    # 7. Output the Best Solution
    best_cell = min((cell for row in grid for cell in row), key=lambda x: x["cost"])
    return best_cell

if __name__ == "__main__":
    random.seed(42)
    best = run_parallel_cellular_vrp()
    print("=== OPTIMAL VEHICLE ROUTING SOLUTION ===")
    print(f"Minimum Total Distance: {best['cost']:.2f} units\n")
    for idx, route in enumerate(best["plan"], start=1):
        load = sum(DEMANDS[c] for c in route)
        path_str = " -> ".join(["Depot"] + [f"Customer {c}" for c in route] + ["Depot"])
        print(f"Truck {idx} (Load: {load}/{TRUCK_CAPACITY}): {path_str}")
