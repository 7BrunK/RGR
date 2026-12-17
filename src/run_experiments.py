"""Compile and run all three implementations, collect timings.

Outputs:
  results/<samples>.csv                -- simulated samples (360 / 5000 values)
  results/timings.csv                  -- benchmark summary
  results/benchmark_details.json       -- raw benchmark JSON records
"""

import csv
import json
import os
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
BUILD = ROOT / "build"
RESULTS.mkdir(exist_ok=True)
BUILD.mkdir(exist_ok=True)


def run(cmd):
    print("$", " ".join(str(c) for c in cmd), flush=True)
    completed = subprocess.run(
        [str(c) for c in cmd],
        cwd=ROOT,
        check=True,
        text=True,
        capture_output=True,
    )
    if completed.stderr.strip():
        print(completed.stderr.strip(), file=sys.stderr)
    return completed.stdout


def compile_cpp():
    subprocess.run(
        ["g++", "-O2", "-std=c++17", "src/cpp/hypergeometric.cpp",
         "-o", "build/hypergeometric_cpp"],
        cwd=ROOT, check=True,
    )
    subprocess.run(
        ["g++", "-O2", "-std=c++17", "src/cpp/uniform.cpp",
         "-o", "build/uniform_cpp"],
        cwd=ROOT, check=True,
    )


def main():
    compile_cpp()

    # Repeat counts chosen so that each benchmark takes roughly 0.5-1.5 s.
    runs = [
        # task, implementation label, output sample file, command (includes reps)
        ("hypergeometric", "C++",
         "results/hypergeometric_cpp.csv",
         ["build/hypergeometric_cpp", "results/hypergeometric_cpp.csv", "1000"]),
        ("hypergeometric", "Python (без библиотек)",
         "results/hypergeometric_python_manual.csv",
         ["python3", "src/python_manual/hypergeometric.py",
          "results/hypergeometric_python_manual.csv", "50"]),
        ("hypergeometric", "Python (NumPy)",
         "results/hypergeometric_python_libs.csv",
         ["python3", "src/python_libs/hypergeometric.py",
          "results/hypergeometric_python_libs.csv", "30000"]),

        ("uniform", "C++",
         "results/uniform_cpp.csv",
         ["build/uniform_cpp", "results/uniform_cpp.csv", "20000"]),
        ("uniform", "Python (без библиотек)",
         "results/uniform_python_manual.csv",
         ["python3", "src/python_manual/uniform.py",
          "results/uniform_python_manual.csv", "1000"]),
        ("uniform", "Python (NumPy)",
         "results/uniform_python_libs.csv",
         ["python3", "src/python_libs/uniform.py",
          "results/uniform_python_libs.csv", "50000"]),
    ]

    records = []
    for task, impl, samples_file, cmd in runs:
        output = run(cmd)
        record = json.loads(output)
        record["task"] = task
        record["implementation"] = impl
        record["samples_file"] = samples_file
        records.append(record)
        print(
            f"  -> {task} / {impl}: "
            f"{record['mean_ms_per_task']:.6f} ms per task "
            f"({record['reps']} reps, total {record['total_seconds']:.3f} s)"
        )

    with open(RESULTS / "benchmark_details.json", "w", encoding="utf-8") as f:
        json.dump(records, f, ensure_ascii=False, indent=2)

    fields = [
        "task", "implementation", "reps", "mean_ms_per_task",
        "median_ms_per_task", "std_ms_per_task", "total_seconds",
        "samples_file",
    ]
    with open(RESULTS / "timings.csv", "w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fieldnames=fields)
        writer.writeheader()
        for rec in records:
            writer.writerow({k: rec.get(k, "") for k in fields})

    print("Saved results/timings.csv and results/benchmark_details.json")


if __name__ == "__main__":
    main()
