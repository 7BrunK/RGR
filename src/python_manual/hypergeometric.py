"""Python implementation WITHOUT specialized libraries (standard library only).

Variant N = 18:
  M = 500 parts, D = 5*N = 90 defective,
  sample size n = 2*N = 36,
  number of samples = N*20 = 360.
Algorithm: build a list of 500 elements with 90 marked as "success",
shuffle manually (Fisher-Yates, using random.random() only),
take the first 36 elements and count successes.
"""

import json
import random
import statistics
import sys
import time

N = 18
TOTAL = 500
DEFECTIVE = 5 * N       # 90
SAMPLE_SIZE = 2 * N     # 36
NUM_SAMPLES = N * 20    # 360


def draw_hypergeometric(total, defective, sample_size):
    items = [1] * defective + [0] * (total - defective)
    # Manual Fisher-Yates shuffle using random.random().
    for i in range(total - 1, 0, -1):
        j = int(random.random() * (i + 1))
        items[i], items[j] = items[j], items[i]
    successes = 0
    for i in range(sample_size):
        successes += items[i]
    return successes


def main():
    samples_path = sys.argv[1] if len(sys.argv) > 1 else "results/hypergeometric_python_manual.csv"
    reps = int(sys.argv[2]) if len(sys.argv) > 2 else 100

    random.seed(20260218)

    samples = [draw_hypergeometric(TOTAL, DEFECTIVE, SAMPLE_SIZE)
               for _ in range(NUM_SAMPLES)]
    with open(samples_path, "w", encoding="utf-8") as f:
        f.write("x\n")
        for value in samples:
            f.write(f"{value}\n")

    # Warm-up.
    for _ in range(3):
        draw_hypergeometric(TOTAL, DEFECTIVE, SAMPLE_SIZE)

    durations_ms = []
    for _ in range(reps):
        t0 = time.perf_counter()
        last = 0
        for _ in range(NUM_SAMPLES):
            last = draw_hypergeometric(TOTAL, DEFECTIVE, SAMPLE_SIZE)
        t1 = time.perf_counter()
        durations_ms.append((t1 - t0) * 1000.0)

    total_ms = sum(durations_ms)
    mean_ms = total_ms / reps
    std_ms = statistics.pstdev(durations_ms)
    median_ms = statistics.median(durations_ms)

    result = {
        "implementation": "Python (без библиотек)",
        "task": "hypergeometric",
        "samples_file": samples_path,
        "reps": reps,
        "mean_ms_per_task": mean_ms,
        "median_ms_per_task": median_ms,
        "std_ms_per_task": std_ms,
        "total_seconds": total_ms / 1000.0,
        "checksum": last,
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
