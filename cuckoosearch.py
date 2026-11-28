import math
import numpy as np

# Set seed for reproducibility
np.random.seed(42)

# Hospital & patient setup (50 waiting/queued patients, 3 doctors)
NUM_PATIENTS = 50
NUM_DOCTORS = 3

# Consultation duration (minutes) and urgency weight (1.0 = routine, 2.0 = high urgency)
service_times = np.random.choice(
    [5, 10, 15, 20, 25], size=NUM_PATIENTS, p=[0.2, 0.3, 0.25, 0.15, 0.1]
).astype(float)
urgency = np.random.choice(
    [1.0, 1.4, 2.0], size=NUM_PATIENTS, p=[0.65, 0.2, 0.15]
)
arrival_times = np.zeros(NUM_PATIENTS)


def evaluate_schedule(schedule_order: np.ndarray) -> float:
    """
    Fitness function (lower is better):
    Computes urgency-weighted average waiting time plus a small doctor workload penalty.
    """
    doc_available_time = np.zeros(NUM_DOCTORS)
    doc_workload = np.zeros(NUM_DOCTORS)
    total_weighted_wait = 0.0

    for patient_id in schedule_order:
        arr = arrival_times[patient_id]
        dur = service_times[patient_id]
        urg = urgency[patient_id]

        # Assign patient to the doctor who becomes free earliest
        doc = int(np.argmin(doc_available_time))
        start_time = max(arr, doc_available_time[doc])
        wait_time = start_time - arr

        doc_available_time[doc] = start_time + dur
        doc_workload[doc] += dur
        total_weighted_wait += wait_time * urg

    workload_imbalance = np.std(doc_workload) * 0.15
    return (total_weighted_wait / NUM_PATIENTS) + workload_imbalance


def levy_flight_step(step_scale: float = 0.9, beta: float = 1.5) -> float:
    """Generates a Lévy-distributed step size (frequent small steps, rare large jumps)."""
    numerator = math.gamma(1 + beta) * math.sin(math.pi * beta / 2)
    denominator = math.gamma((1 + beta) / 2) * beta * (2 ** ((beta - 1) / 2))
    sigma_u = (numerator / denominator) ** (1 / beta)

    u = np.random.normal(0, sigma_u)
    v = np.random.normal(0, 1)
    step = u / (abs(v) ** (1 / beta))
    return step * step_scale


def mutate_schedule(schedule: np.ndarray, step_size: float) -> np.ndarray:
    """Applies small local swaps or larger queue jumps based on Lévy step magnitude."""
    new_sched = schedule.copy()
    num_swaps = max(1, min(18, int(abs(round(step_size))) + 2))

    if abs(step_size) < 2.5:
        # Small step: swap adjacent patients in the queue
        for _ in range(num_swaps):
            idx = np.random.randint(0, NUM_PATIENTS - 1)
            new_sched[idx], new_sched[idx + 1] = new_sched[idx + 1], new_sched[idx]
    else:
        # Large jump: swap arbitrary positions across the schedule
        for _ in range(num_swaps):
            i, j = np.random.choice(NUM_PATIENTS, size=2, replace=False)
            new_sched[i], new_sched[j] = new_sched[j], new_sched[i]

    return new_sched


def cuckoo_search_hospital(
    num_nests: int = 25,
    iterations: int = 400,
    pa: float = 0.25,
    alpha: float = 0.9,
):
    """Runs Cuckoo Search to minimize weighted patient waiting time."""
    baseline_schedule = np.arange(NUM_PATIENTS)
    baseline_fitness = evaluate_schedule(baseline_schedule)

    # Initialize host nests (candidate schedules)
    nests = [np.random.permutation(NUM_PATIENTS) for _ in range(num_nests)]
    fitness = np.array([evaluate_schedule(nest) for nest in nests])

    best_idx = int(np.argmin(fitness))
    best_schedule = nests[best_idx].copy()
    best_fitness = float(fitness[best_idx])

    for it in range(1, iterations + 1):
        # 1. Pick a schedule and generate a new "cuckoo egg" via Lévy flight
        cuckoo_idx = np.random.randint(0, num_nests)
        step = levy_flight_step(step_scale=alpha)
        cuckoo_sched = mutate_schedule(nests[cuckoo_idx], step)
        cuckoo_fit = evaluate_schedule(cuckoo_sched)

        # 2. Compare against a random nest; replace if better
        rand_idx = np.random.randint(0, num_nests)
        if cuckoo_fit < fitness[rand_idx]:
            nests[rand_idx] = cuckoo_sched
            fitness[rand_idx] = cuckoo_fit

        # 3. Abandon fraction pa of worst schedules and generate fresh ones
        worst_count = max(1, int(pa * num_nests))
        worst_indices = np.argsort(fitness)[-worst_count:]
        for w_idx in worst_indices:
            if np.random.rand() < pa:
                nests[w_idx] = np.random.permutation(NUM_PATIENTS)
                fitness[w_idx] = evaluate_schedule(nests[w_idx])

        # 4. Track global best schedule
        current_best_idx = int(np.argmin(fitness))
        if fitness[current_best_idx] < best_fitness:
            best_fitness = float(fitness[current_best_idx])
            best_schedule = nests[current_best_idx].copy()

        if it in [1, 100, 200, 300, 400]:
            print(f"Iteration {it:3d} | Best Avg Weighted Wait: {best_fitness:6.2f} mins")

    return baseline_fitness, best_fitness, best_schedule


if __name__ == "__main__":
    fcfs_wait, opt_wait, best_order = cuckoo_search_hospital()
    reduction_pct = ((fcfs_wait - opt_wait) / fcfs_wait) * 100

    print("-" * 52)
    print(f"Baseline (Arrival Order) Wait : {fcfs_wait:.2f} mins")
    print(f"Optimized (Cuckoo Search) Wait: {opt_wait:.2f} mins")
    print(f"Wait Time Reduction           : {reduction_pct:.1f}%")
    print("Top 10 Scheduled Patient IDs  :", best_order[:10].tolist())
