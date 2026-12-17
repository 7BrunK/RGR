"""Python implementation WITH specialized libraries (NumPy).

Variant N = 18:
  M = 500 parts, D = 5*N = 90 defective,
  sample size n = 2*N = 36,
  number of samples = N*20 = 360.
Modeling uses numpy.random.Generator.hypergeometric.
"""

import json
import sys
import time

import numpy as np

N = 18
TOTAL = 500
DEFECTIVE = 5 * N       # 90
SAMPLE_SIZE = 2 * N     # 36
NUM_SAMPLES = N * 20    # 360


def main():
    samples_path = sys.argv[1] if len(sys.argv) > 1 else "results/hypergeometric_python_libs.csv"
    reps = int(sys.argv[2]) if len(sys.argv) > 2 else 20000

    rng = np.random.default_rng(20260218)

    samples = rng.hypergeometric(
        ngood=DEFECTIVE,
        nbad=TOTAL - DEFECTIVE,
        nsample=SAMPLE_SIZE,
        size=NUM_SAMPLES,
    )
    np.savetxt(samples_path, samples, fmt="%d", header="x", comments="")

    # Warm-up.
    for _ in range(20):
        rng.hypergeometric(DEFECTIVE, TOTAL - DEFECTIVE, SAMPLE_SIZE,
                           size=NUM_SAMPLES)

    durations_ms = []
    last = None
    for _ in range(reps):
        t0 = time.perf_counter()
        last = rng.hypergeometric(DEFECTIVE, TOTAL - DEFECTIVE, SAMPLE_SIZE,
                                  size=NUM_SAMPLES)
        t1 = time.perf_counter()
        durations_ms.append((t1 - t0) * 1000.0)

    durations = np.asarray(durations_ms)
    result = {
        "implementation": "Python (NumPy)",
        "task": "hypergeometric",
        "samples_file": samples_path,
        "reps": reps,
        "mean_ms_per_task": float(durations.mean()),
        "median_ms_per_task": float(np.median(durations)),
        "std_ms_per_task": float(durations.std()),
        "total_seconds": float(durations.sum() / 1000.0),
        "checksum": int(last.sum()),
    }
    print(json.dumps(result, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
