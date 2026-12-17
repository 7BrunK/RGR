"""Python implementation WITH specialized libraries (NumPy).

Variant N = 18: uniform distribution on [N-12, N-9] = [6, 9],
volume = 5000 points.
Modeling uses numpy.random.Generator.uniform.
"""

import json
import sys
import time

import numpy as np

N = 18
A = N - 12      # 6
B = N - 9       # 9
COUNT = 5000


def main():
    samples_path = sys.argv[1] if len(sys.argv) > 1 else "results/uniform_python_libs.csv"
    reps = int(sys.argv[2]) if len(sys.argv) > 2 else 50000

    rng = np.random.default_rng(20260218)

    samples = rng.uniform(A, B, size=COUNT)
    np.savetxt(samples_path, samples, fmt="%.12f", header="x", comments="")

    # Warm-up.
    for _ in range(20):
        rng.uniform(A, B, size=COUNT)

    durations_ms = []
    last = None
    for _ in range(reps):
        t0 = time.perf_counter()
        last = rng.uniform(A, B, size=COUNT)
        t1 = time.perf_counter()
        durations_ms.append((t1 - t0) * 1000.0)

    durations = np.asarray(durations_ms)
    result = {
        "implementation": "Python (NumPy)",
        "task": "uniform",
        "samples_file": samples_path,
        "reps": reps,
        "mean_ms_per_task": float(durations.mean()),
        "median_ms_per_task": float(np.median(durations)),
        "std_ms_per_task": float(durations.std()),
        "total_seconds": float(durations.sum() / 1000.0),
        "checksum": float(last[0] + last[-1]),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
