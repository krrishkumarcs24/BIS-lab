import random

JOB_TIMES = {
    "J1": 4, "J2": 7, "J3": 2, "J4": 5, "J5": 8,
    "J6": 3, "J7": 6, "J8": 4, "J9": 9, "J10": 3
}
NUM_MACHINES = 3

def express_and_evaluate(chromosome: list[str]):
    machine_loads = [0] * NUM_MACHINES
    machine_schedules: list[list[str]] = [[] for _ in range(NUM_MACHINES)]

    for job_id in chromosome:
        earliest_machine = machine_loads.index(min(machine_loads))
        machine_schedules[earliest_machine].append(job_id)
        machine_loads[earliest_machine] += JOB_TIMES[job_id]

    makespan = max(machine_loads)
    fitness = 1.0 / makespan
    return fitness, makespan, machine_schedules, machine_loads

def tournament_selection(population: list[list[str]], fitnesses: list[float], k: int = 3) -> list[str]:
    selected_indices = random.sample(range(len(population)), k)
    best_idx = max(selected_indices, key=lambda idx: fitnesses[idx])
    return population[best_idx][:]

def ordered_crossover(parent1: list[str], parent2: list[str]) -> list[str]:
    size = len(parent1)
    start, end = sorted(random.sample(range(size), 2))
    
    child: list[str | None] = [None] * size
    child[start:end + 1] = parent1[start:end + 1]
    
    p2_remaining = [gene for gene in parent2 if gene not in child]
    idx = 0
    for i in range(size):
        if child[i] is None:
            child[i] = p2_remaining[idx]
            idx += 1
    return [gene for gene in child if gene is not None]

def mutate(chromosome: list[str], mutation_rate: float) -> list[str]:
    if random.random() < mutation_rate:
        i, j = random.sample(range(len(chromosome)), 2)
        chromosome[i], chromosome[j] = chromosome[j], chromosome[i]
    return chromosome

def run_gea_job_scheduling():
    POP_SIZE = 40
    CROSSOVER_RATE = 0.8
    MUTATION_RATE = 0.15
    MAX_GENERATIONS = 100
    job_list = list(JOB_TIMES.keys())

    population = [random.sample(job_list, len(job_list)) for _ in range(POP_SIZE)]

    best_overall_chromosome: list[str] = population[0][:]
    best_overall_fitness = -1.0

    for _ in range(1, MAX_GENERATIONS + 1):
        fitnesses = []
        for chrom in population:
            fit, _, _, _ = express_and_evaluate(chrom)
            fitnesses.append(fit)
            if fit > best_overall_fitness:
                best_overall_fitness = fit
                best_overall_chromosome = chrom[:]

        new_population = []
        while len(new_population) < POP_SIZE:
            parent1 = tournament_selection(population, fitnesses)
            parent2 = tournament_selection(population, fitnesses)

            if random.random() < CROSSOVER_RATE:
                child1 = ordered_crossover(parent1, parent2)
                child2 = ordered_crossover(parent2, parent1)
            else:
                child1, child2 = parent1[:], parent2[:]

            child1 = mutate(child1, MUTATION_RATE)
            child2 = mutate(child2, MUTATION_RATE)

            new_population.extend([child1, child2])

        population = new_population[:POP_SIZE]

    _, min_makespan, best_schedules, loads = express_and_evaluate(best_overall_chromosome)
    return best_overall_chromosome, min_makespan, best_schedules, loads

if __name__ == "__main__":
    random.seed(42)
    best_seq, makespan, schedules, machine_loads = run_gea_job_scheduling()

    print("=== OPTIMAL JOB SCHEDULING VIA GEA ===")
    print(f"Best Genetic Sequence : {' -> '.join(best_seq)}")
    print(f"Minimum Total Time    : {makespan} hours\n")

    for m_idx in range(NUM_MACHINES):
        tasks = [f"{job} ({JOB_TIMES[job]}h)" for job in schedules[m_idx]]
        print(f"Machine {m_idx + 1} [Total: {machine_loads[m_idx]}h]: {', '.join(tasks)}")
