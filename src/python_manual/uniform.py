"""Python implementation WITHOUT specialized libraries (standard library only).

Variant N = 18: uniform distribution on [N-12, N-9] = [6, 9],
volume = 5000 points.
Algorithm: X = a + alpha * (b - a), where alpha ~ U[0, 1].
"""

import json
import random
import statistics
import sys
import time

N = 18
A = N - 12      # 6
B = N - 9       # 9
COUNT = 5000


def generate_uniform(a, b, count):
    return [a + random.random() * (b - a) for _ in range(count)]


def main():
    samples_path = sys.argv[1] if len(sys.argv) > 1 else "results/uniform_python_manual.csv"
    reps = int(sys.argv[2]) if len(sys.argv) > 2 else 500

    random.seed(20260218)

    samples = generate_uniform(A, B, COUNT)
    with open(samples_path, "w", encoding="utf-8") as f:
        f.write("x\n")
        for value in samples:
            f.write(f"{value:.12f}\n")

    # Warm-up.
    for _ in range(3):
        generate_uniform(A, B, COUNT)

    durations_ms = []
    last = None
    for _ in range(reps):
        t0 = time.perf_counter()
        last = generate_uniform(A, B, COUNT)
        t1 = time.perf_counter()
        durations_ms.append((t1 - t0) * 1000.0)

    total_ms = sum(durations_ms)
    mean_ms = total_ms / reps
    std_ms = statistics.pstdev(durations_ms)
    median_ms = statistics.median(durations_ms)

    result = {
        "implementation": "Python (без библиотек)",
        "task": "uniform",
        "samples_file": samples_path,
        "reps": reps,
        "mean_ms_per_task": mean_ms,
        "median_ms_per_task": median_ms,
        "std_ms_per_task": std_ms,
        "total_seconds": total_ms / 1000.0,
        "checksum": last[0] + last[-1],
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
