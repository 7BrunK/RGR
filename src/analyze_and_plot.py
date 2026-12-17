"""Theoretical distributions, comparison of 3 implementations, plots.

Uses NumPy and Matplotlib for analysis/visualization only.
Generates:
  results/hypergeometric_law.csv
  results/analysis_summary.json
  graphs/hypergeometric_polygon.png
  graphs/hypergeometric_cdf.png
  graphs/uniform_density.png
  graphs/uniform_cdf.png
  graphs/time_hypergeometric.png
  graphs/time_uniform.png
"""

import csv
import json
import math
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

ROOT = Path(__file__).resolve().parent.parent
RESULTS = ROOT / "results"
GRAPHS = ROOT / "graphs"
GRAPHS.mkdir(exist_ok=True)

# ---------------------------------------------------------------------------
# Variant parameters
# ---------------------------------------------------------------------------
N = 18

# Hypergeometric
TOTAL = 500
DEFECTIVE = 5 * N                  # 90
SAMPLE_SIZE = 2 * N                # 36
NUM_SAMPLES = N * 20               # 360

# Uniform
A = N - 12                         # 6
B = N - 9                          # 9
UNIFORM_COUNT = 5000

IMPL_FILES = {
    "C++": {
        "hypergeometric": RESULTS / "hypergeometric_cpp.csv",
        "uniform": RESULTS / "uniform_cpp.csv",
        "color": "#1f77b4",
    },
    "Python (без библиотек)": {
        "hypergeometric": RESULTS / "hypergeometric_python_manual.csv",
        "uniform": RESULTS / "uniform_python_manual.csv",
        "color": "#ff7f0e",
    },
    "Python (NumPy)": {
        "hypergeometric": RESULTS / "hypergeometric_python_libs.csv",
        "uniform": RESULTS / "uniform_python_libs.csv",
        "color": "#2ca02c",
    },
}

plt.rcParams.update({
    "font.family": "DejaVu Sans",
    "font.size": 10,
    "axes.grid": True,
    "grid.alpha": 0.3,
    "figure.autolayout": True,
})


def load_samples(path):
    data = np.loadtxt(path, skiprows=1)
    return np.atleast_1d(data)


def theoretical_hypergeometric_pmf():
    denom = math.comb(TOTAL, SAMPLE_SIZE)
    ks = np.arange(0, SAMPLE_SIZE + 1)
    probs = np.array([
        math.comb(DEFECTIVE, int(k)) *
        math.comb(TOTAL - DEFECTIVE, SAMPLE_SIZE - int(k)) / denom
        for k in ks
    ])
    return ks, probs


def theoretical_hypergeometric_stats(ks, probs):
    mean = float(np.sum(ks * probs))
    var = float(np.sum((ks - mean) ** 2 * probs))
    std = math.sqrt(var)
    mode = int(ks[int(np.argmax(probs))])
    skewness = float(np.sum((ks - mean) ** 3 * probs) / std ** 3)
    kurtosis = float(np.sum((ks - mean) ** 4 * probs) / var ** 2 - 3.0)
    return {
        "mean": mean,
        "variance": var,
        "std": std,
        "mode": mode,
        "skewness": skewness,
        "kurtosis_excess": kurtosis,
    }


def sample_stats(values):
    return {
        "n": int(len(values)),
        "mean": float(np.mean(values)),
        "variance": float(np.var(values, ddof=1)),
        "std": float(np.std(values, ddof=1)),
        "min": float(np.min(values)),
        "max": float(np.max(values)),
    }


# ---------------------------------------------------------------------------
# Hypergeometric analysis
# ---------------------------------------------------------------------------
def analyze_hypergeometric():
    ks, pmf = theoretical_hypergeometric_pmf()
    cdf = np.cumsum(pmf)
    theory = theoretical_hypergeometric_stats(ks, pmf)

    print(f"Hypergeometric: sum(pmf) = {pmf.sum():.12f}")
    print(f"  theory: mean={theory['mean']:.6f}, var={theory['variance']:.6f}, "
          f"std={theory['std']:.6f}, mode={theory['mode']}")

    impl_stats = {}
    freq_table = {}
    for name, info in IMPL_FILES.items():
        vals = load_samples(info["hypergeometric"])
        assert len(vals) == NUM_SAMPLES
        assert np.all(vals >= 0) and np.all(vals <= SAMPLE_SIZE)
        assert np.allclose(vals, np.round(vals))
        vals_int = vals.astype(int)
        counts = np.bincount(vals_int, minlength=SAMPLE_SIZE + 1)[:SAMPLE_SIZE + 1]
        freq = counts / NUM_SAMPLES
        freq_table[name] = freq
        st = sample_stats(vals)
        st["max_abs_pmf_error"] = float(np.max(np.abs(freq - pmf)))
        st["max_abs_cdf_error"] = float(np.max(np.abs(np.cumsum(freq) - cdf)))
        impl_stats[name] = st
        print(f"  {name}: mean={st['mean']:.6f}, var={st['variance']:.6f}, "
              f"std={st['std']:.6f}, max|dF|={st['max_abs_cdf_error']:.4f}")

    # Distribution law table.
    with open(RESULTS / "hypergeometric_law.csv", "w", encoding="utf-8",
              newline="") as f:
        fieldnames = ["k", "P_theory", "F_theory"] + [
            f"freq_{i}" for i in range(len(IMPL_FILES))
        ]
        writer = csv.DictWriter(f, fieldnames=fieldnames)
        writer.writeheader()
        names = list(IMPL_FILES.keys())
        for idx, k in enumerate(ks):
            row = {
                "k": int(k),
                "P_theory": f"{pmf[idx]:.10f}",
                "F_theory": f"{cdf[idx]:.10f}",
            }
            for i, name in enumerate(names):
                row[f"freq_{i}"] = f"{freq_table[name][idx]:.6f}"
            writer.writerow(row)

    # Polygon of distribution.
    fig, ax = plt.subplots(figsize=(10, 6))
    ax.plot(ks, pmf, "-o", color="black", linewidth=2.2, markersize=6,
            label="Теоретический закон P(X=k)", zorder=5)
    markers = {"C++": "s", "Python (без библиотек)": "^",
               "Python (NumPy)": "D"}
    for name, info in IMPL_FILES.items():
        ax.plot(ks, freq_table[name], linestyle="none",
                marker=markers[name], markersize=5, alpha=0.65,
                color=info["color"],
                label=f"Эмпирическая частота: {name}")
    ax.set_title("Гипергеометрическое распределение: многоугольник распределения\n"
                 f"X — число бракованных деталей в выборке (n={SAMPLE_SIZE}, "
                 f"M={TOTAL}, D={DEFECTIVE}, {NUM_SAMPLES} выборок)")
    ax.set_xlabel("k — число бракованных деталей")
    ax.set_ylabel("P(X = k)")
    ax.set_xticks(ks[::2])
    ax.legend(fontsize=8, loc="upper right")
    ax.set_xlim(-0.5, SAMPLE_SIZE + 0.5)
    fig.savefig(GRAPHS / "hypergeometric_polygon.png", dpi=150)
    plt.close(fig)

    # Step CDF.
    fig, ax = plt.subplots(figsize=(10, 6))
    # Extend CDF to left/right for clarity.
    x_ext = np.concatenate(([-1], ks, [SAMPLE_SIZE + 1]))
    f_ext = np.concatenate(([0.0], cdf, [1.0]))
    ax.step(x_ext, f_ext, where="post", color="black", linewidth=2.2,
            label="Теоретическая функция распределения F(x)")
    for name, info in IMPL_FILES.items():
        vals = load_samples(info["hypergeometric"])
        xs = np.arange(0, SAMPLE_SIZE + 2)
        ecdf = np.array([np.mean(vals <= k) for k in xs])
        ax.step(xs, ecdf, where="post", linewidth=1.2, alpha=0.75,
                color=info["color"], linestyle="--",
                label=f"Эмпирическая F(x): {name}")
    ax.set_title("Гипергеометрическое распределение: функция распределения")
    ax.set_xlabel("x")
    ax.set_ylabel("F(x) = P(X ≤ x)")
    ax.set_xlim(-1.2, SAMPLE_SIZE + 1.4)
    ax.set_ylim(-0.02, 1.04)
    ax.set_xticks(np.arange(0, SAMPLE_SIZE + 1, 2))
    ax.legend(fontsize=8, loc="lower right")
    fig.savefig(GRAPHS / "hypergeometric_cdf.png", dpi=150)
    plt.close(fig)

    return {
        "parameters": {
            "M": TOTAL, "D": DEFECTIVE, "n": SAMPLE_SIZE,
            "num_samples": NUM_SAMPLES,
            "k_min": 0, "k_max": SAMPLE_SIZE,
        },
        "theory": theory,
        "implementations": impl_stats,
    }


# ---------------------------------------------------------------------------
# Uniform analysis
# ---------------------------------------------------------------------------
def analyze_uniform():
    mean = (A + B) / 2.0
    variance = (B - A) ** 2 / 12.0
    sigma = math.sqrt(variance)
    two_sigma = 2.0 * sigma
    left = mean - two_sigma
    right = mean + two_sigma
    # For uniform [A, B] the whole interval lies inside (left, right),
    # because two_sigma > (B - A) / 2.
    prob_theory = 1.0 if (left <= A and B <= right) else (
        (min(B, right) - max(A, left)) / (B - A)
    )
    chebyshev_bound = 1.0 - 1.0 / (2.0 ** 2)  # 0.75

    print(f"Uniform [{A}, {B}]: mean={mean}, var={variance}, "
          f"std={sigma:.6f}, 2*sigma={two_sigma:.6f}")
    print(f"  interval ({left:.6f}, {right:.6f}) contains [{A}, {B}]")
    print(f"  P(|X-MX|<2sigma) theory = {prob_theory:.6f}, "
          f"Chebyshev >= {chebyshev_bound:.6f}")

    impl_stats = {}
    for name, info in IMPL_FILES.items():
        vals = load_samples(info["uniform"])
        assert len(vals) == UNIFORM_COUNT
        assert np.all(vals >= A - 1e-12) and np.all(vals <= B + 1e-12)
        st = sample_stats(vals)
        st["all_in_interval"] = bool(np.all((vals > left) & (vals < right)))
        st["empirical_prob_within_2sigma"] = float(
            np.mean(np.abs(vals - mean) < two_sigma)
        )
        st["empirical_prob_within_2sigma_sample_stats"] = float(
            np.mean(np.abs(vals - np.mean(vals)) < 2 * np.std(vals, ddof=1))
        )
        # Empirical CDF max deviation from theoretical CDF on dense grid.
        grid = np.linspace(A, B, 1001)
        theo_cdf = (grid - A) / (B - A)
        emp_cdf = np.array([np.mean(vals <= x) for x in grid])
        st["max_abs_cdf_error"] = float(np.max(np.abs(emp_cdf - theo_cdf)))
        impl_stats[name] = st
        print(f"  {name}: mean={st['mean']:.6f}, var={st['variance']:.6f}, "
              f"std={st['std']:.6f}, P_emp={st['empirical_prob_within_2sigma']:.6f}, "
              f"max|dF|={st['max_abs_cdf_error']:.4f}")

    # Density plot: 3 panels (one per implementation) + theoretical density.
    fig, axes = plt.subplots(3, 1, figsize=(10, 9), sharex=True)
    x_plot = np.linspace(A - 0.5, B + 0.5, 1000)
    density = np.where((x_plot >= A) & (x_plot <= B), 1.0 / (B - A), 0.0)
    bins = np.linspace(A, B, 31)
    for ax, (name, info) in zip(axes, IMPL_FILES.items()):
        vals = load_samples(info["uniform"])
        ax.hist(vals, bins=bins, density=True, color=info["color"],
                alpha=0.55, edgecolor="white", label="Гистограмма (5000 точек)")
        ax.plot(x_plot, density, color="black", linewidth=2.0,
                label="Теоретическая плотность f(x)=1/3")
        ax.set_title(f"Равномерное распределение на [6, 9]: {name}")
        ax.set_ylabel("f(x)")
        ax.set_ylim(0, 0.55)
        ax.legend(fontsize=8, loc="upper right")
    axes[-1].set_xlabel("x")
    fig.suptitle("Плотность равномерного распределения и гистограммы реализаций",
                 y=1.0)
    fig.savefig(GRAPHS / "uniform_density.png", dpi=150,
                bbox_inches="tight")
    plt.close(fig)

    # CDF plot.
    fig, ax = plt.subplots(figsize=(10, 6))
    x_plot = np.linspace(A - 0.5, B + 0.5, 1000)
    cdf_theory = np.clip((x_plot - A) / (B - A), 0.0, 1.0)
    ax.plot(x_plot, cdf_theory, color="black", linewidth=2.2,
            label="Теоретическая F(x)")
    for name, info in IMPL_FILES.items():
        vals = load_samples(info["uniform"])
        xs = np.sort(vals)
        ys = np.arange(1, len(xs) + 1) / len(xs)
        ax.step(xs, ys, where="post", linewidth=1.1, alpha=0.75,
                color=info["color"], linestyle="--",
                label=f"Эмпирическая F(x): {name}")
    ax.set_title("Равномерное распределение на [6, 9]: функция распределения")
    ax.set_xlabel("x")
    ax.set_ylabel("F(x)")
    ax.set_xlim(A - 0.5, B + 0.5)
    ax.set_ylim(-0.02, 1.04)
    ax.legend(fontsize=8, loc="lower right")
    fig.savefig(GRAPHS / "uniform_cdf.png", dpi=150)
    plt.close(fig)

    return {
        "parameters": {"a": A, "b": B, "count": UNIFORM_COUNT},
        "theory": {
            "mean": mean,
            "variance": variance,
            "std": sigma,
            "two_sigma": two_sigma,
            "interval_2sigma": [left, right],
            "probability_within_2sigma": prob_theory,
            "chebyshev_lower_bound": chebyshev_bound,
        },
        "implementations": impl_stats,
    }


# ---------------------------------------------------------------------------
# Timing plots
# ---------------------------------------------------------------------------
def plot_timings():
    with open(RESULTS / "benchmark_details.json", encoding="utf-8") as f:
        records = json.load(f)

    order = ["C++", "Python (без библиотек)", "Python (NumPy)"]
    colors = [IMPL_FILES[name]["color"] for name in order]

    configs = [
        ("hypergeometric", "time_hypergeometric.png",
         "Гипергеометрическое распределение: время выполнения\n"
         "(360 выборок по 36 деталей из партии 500, 90 бракованных)"),
        ("uniform", "time_uniform.png",
         "Равномерное распределение на [6, 9]: время выполнения\n"
         "(5000 точек)"),
    ]

    for task, filename, title in configs:
        by_impl = {r["implementation"]: r for r in records if r["task"] == task}
        means = np.array([by_impl[name]["mean_ms_per_task"] for name in order])
        stds = np.array([by_impl[name]["std_ms_per_task"] for name in order])
        reps = [by_impl[name]["reps"] for name in order]
        labels = [f"{name}\n({rep} повторов)" for name, rep in zip(order, reps)]

        fig, ax = plt.subplots(figsize=(9, 6))
        x = np.arange(len(order))
        bars = ax.bar(x, means, yerr=stds, capsize=5, color=colors,
                      alpha=0.85, edgecolor="black", linewidth=0.8,
                      error_kw={"elinewidth": 1.0, "ecolor": "black"})
        ax.set_yscale("log")
        ax.set_xticks(x)
        ax.set_xticklabels(labels, fontsize=9)
        ax.set_ylabel("Среднее время на одну задачу, мс (лог. шкала)")
        ax.set_title(title)
        ymin = min(means) * 0.3
        ymax = max(means) * 5.0
        ax.set_ylim(ymin, ymax)
        for rect, mean in zip(bars, means):
            ax.annotate(f"{mean:.4g} мс",
                        xy=(rect.get_x() + rect.get_width() / 2, mean),
                        xytext=(0, 3), textcoords="offset points",
                        ha="center", va="bottom", fontsize=10,
                        fontweight="bold")
        ax.grid(True, which="both", alpha=0.25)
        fig.savefig(GRAPHS / filename, dpi=150)
        plt.close(fig)
        print(f"Saved graphs/{filename}")


def main():
    summary = {}
    summary["hypergeometric"] = analyze_hypergeometric()
    summary["uniform"] = analyze_uniform()
    with open(RESULTS / "analysis_summary.json", "w", encoding="utf-8") as f:
        json.dump(summary, f, ensure_ascii=False, indent=2)
    plot_timings()
    print("Saved results/analysis_summary.json and all graphs")


if __name__ == "__main__":
    main()
