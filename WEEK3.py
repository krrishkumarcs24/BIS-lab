
import random

n = int(input("Enter number of airports: "))

airports = []

print("\nEnter airport codes:")
for i in range(n):
    airport = input(f"Airport {i+1}: ").upper()
    airports.append(airport)

distance = {airport: {} for airport in airports}

connections = int(input("\nEnter number of flight connections: "))

print("\nEnter connections and distances:")
for i in range(connections):
    a, b, d = input(
        "Enter source destination distance: "
    ).upper().split()

    d = float(d)

    if a not in distance or b not in distance or a == b or d <= 0:
        print("Invalid connection. Please enter again.")
        continue

    distance[a][b] = d
    distance[b][a] = d

source = input("\nEnter source airport: ").upper()
destination = input("Enter destination airport: ").upper()

if source not in distance or destination not in distance or source == destination:
    print("Invalid source or destination.")
    raise SystemExit

num_ants = int(input("Enter number of ants: "))
iterations = int(input("Enter number of iterations: "))

alpha = 1
beta = 2
rho = 0.5
Q = 100

pheromone = {}

for city in airports:
    for neighbor in distance[city]:
        pheromone[(city, neighbor)] = 1.0

best_route = None
best_distance = float("inf")

for iteration in range(iterations):

    all_routes = []

    for ant in range(num_ants):

        current = source
        route = [current]
        total_distance = 0

        while current != destination:

            neighbors = [
                city for city in distance[current]
                if city not in route
            ]

            if not neighbors:
                break

            probabilities = []

            for city in neighbors:
                tau = pheromone[(current, city)]
                eta = 1 / distance[current][city]

                value = (tau ** alpha) * (eta ** beta)
                probabilities.append(value)

            total = sum(probabilities)
            probabilities = [p / total for p in probabilities]

            next_city = random.choices(
                neighbors,
                weights=probabilities,
                k=1
            )[0]

            total_distance += distance[current][next_city]
            route.append(next_city)
            current = next_city

        if current == destination:
            all_routes.append((route, total_distance))

            if total_distance < best_distance:
                best_distance = total_distance
                best_route = route.copy()

    for edge in pheromone:
        pheromone[edge] *= (1 - rho)

    for route, route_distance in all_routes:

        deposit = Q / route_distance

        for i in range(len(route) - 1):
            edge = (route[i], route[i + 1])
            pheromone[edge] += deposit

    print(f"Iteration {iteration + 1}: "
          f"Best distance = {best_distance}")

print("\nFINAL RESULT")

if best_route:
    print("Source Airport:", source)
    print("Destination Airport:", destination)
    print("Best Route:", " -> ".join(best_route))
    print("Minimum Distance:", best_distance, "km")
else:
    print("No valid route found.")
