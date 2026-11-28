import numpy as np

# --- STEP 1: DEFINE THE PROBLEM ---
# Locations: 0 = Restaurant, 1 = C1, 2 = C2, 3 = C3
distance_matrix = np.array((
    (0, 4, 2, 5),  # From Restaurant
    (4, 0, 3, 2),  # From C1
    (2, 3, 0, 6),  # From C2
    (5, 2, 6, 0),  # From C3
))

time_matrix = np.array((
    (0, 10, 5, 15),  # From Restaurant
    (10, 0, 8, 4),  # From C1
    (5, 8, 0, 18),  # From C2
    (15, 4, 18, 0),  # From C3
))



def evaluate_fitness(wolf_position):
  # Decode continuous wolf position into customer sequence (1, 2, 3)
  customer_order = np.argsort(wolf_position) + 1
  route = [0] + list(customer_order) + [0]  # Start and end at Restaurant (0)

  total_distance = 0
  total_time = 0

  for i in range(len(route) - 1):
    total_distance += distance_matrix[route[i]][route[i + 1]]
    total_time += time_matrix[route[i]][route[i + 1]]

  total_fuel = total_distance * 0.05  # 0.05 liters per km
  # Combined weighted fitness (lower is better)
  fitness = 0.5 * total_time + 0.5 * (total_fuel * 100)
  return fitness, route, total_time, total_fuel


# --- STEP 2: INITIALIZE PARAMETERS ---
num_wolves = 10
max_iter = 50
dim = 3  # 3 customers

# --- STEP 3: INITIALIZE POPULATION ---
positions = np.random.uniform(0, 1, (num_wolves, dim))

alpha_pos, beta_pos, delta_pos = np.zeros(dim), np.zeros(dim), np.zeros(dim)
alpha_score, beta_score, delta_score = float("inf"), float("inf"), float("inf")

# --- STEP 6: ITERATE (MAIN LOOP) ---
for iteration in range(max_iter):

  # --- STEP 4: EVALUATE FITNESS ---
  for i in range(num_wolves):
    fitness, _, _, _ = evaluate_fitness(positions[i])

    # Update Alpha, Beta, and Delta leaders
    if fitness < alpha_score:
      delta_score, delta_pos = beta_score, beta_pos.copy()
      beta_score, beta_pos = alpha_score, alpha_pos.copy()
      alpha_score, alpha_pos = fitness, positions[i].copy()
    elif fitness < beta_score:
      delta_score, delta_pos = beta_score, beta_pos.copy()
      beta_score, beta_pos = fitness, positions[i].copy()
    elif fitness < delta_score:
      delta_score, delta_pos = fitness, positions[i].copy()

  # Linearly decrease 'a' from 2 to 0
  a = 2 - iteration * (2 / max_iter)

  # --- STEP 5: UPDATE POSITIONS ---
  for i in range(num_wolves):
    for j in range(dim):
      # Guidance from Alpha
      r1, r2 = np.random.rand(), np.random.rand()
      A1, C1 = 2 * a * r1 - a, 2 * r2
      X1 = alpha_pos[j] - A1 * abs(C1 * alpha_pos[j] - positions[i][j])

      # Guidance from Beta
      r1, r2 = np.random.rand(), np.random.rand()
      A2, C2 = 2 * a * r1 - a, 2 * r2
      X2 = beta_pos[j] - A2 * abs(C2 * beta_pos[j] - positions[i][j])

      # Guidance from Delta
      r1, r2 = np.random.rand(), np.random.rand()
      A3, C3 = 2 * a * r1 - a, 2 * r2
      X3 = delta_pos[j] - A3 * abs(C3 * delta_pos[j] - positions[i][j])

      # Average the three leader suggestions
      positions[i][j] = (X1 + X2 + X3) / 3.0

# --- STEP 7: OUTPUT THE BEST SOLUTION ---
best_fitness, best_route, best_time, best_fuel = evaluate_fitness(alpha_pos)
names = ["Restaurant", "Customer 1", "Customer 2", "Customer 3"]
named_route = " -> ".join([names[stop] for stop in best_route])

print(f"Optimal Route: {named_route}")
print(f"Total Delivery Time: {best_time} mins")
print(f"Total Fuel Used: {best_fuel:.2f} liters")
print(f"Best Fitness Score: {best_fitness:.2f}")
