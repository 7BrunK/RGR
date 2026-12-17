// C++ implementation without specialized statistical libraries.
// Variant N = 18: uniform distribution on [N-12, N-9] = [6, 9],
// volume = 5000 points.
// Algorithm: X = a + alpha * (b - a), where alpha ~ U[0, 1].

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <random>
#include <string>
#include <vector>

static const int N = 18;
static const double A = static_cast<double>(N - 12);  // 6
static const double B = static_cast<double>(N - 9);   // 9
static const int COUNT = 5000;

std::vector<double> generate_uniform(double a, double b, int count,
                                     std::mt19937_64 &rng,
                                     std::uniform_real_distribution<double> &unif) {
    std::vector<double> result(static_cast<size_t>(count));
    for (int i = 0; i < count; ++i) {
        result[i] = a + unif(rng) * (b - a);
    }
    return result;
}

int main(int argc, char **argv) {
    std::string samples_path = (argc > 1) ? argv[1]
                                          : "results/uniform_cpp.csv";
    long long reps = (argc > 2) ? std::stoll(argv[2]) : 20000;

    std::mt19937_64 rng(20260218ULL);
    std::uniform_real_distribution<double> unif(0.0, 1.0);

    std::vector<double> samples = generate_uniform(A, B, COUNT, rng, unif);
    {
        std::ofstream out(samples_path);
        out << std::setprecision(12) << "x\n";
        for (double v : samples) {
            out << v << "\n";
        }
    }

    volatile double sink = 0.0;
    for (int i = 0; i < 5; ++i) {
        auto tmp = generate_uniform(A, B, COUNT, rng, unif);
        sink += tmp.front() + tmp.back();
    }

    std::vector<double> durations_ms;
    durations_ms.reserve(static_cast<size_t>(reps));
    double checksum = 0.0;

    for (long long r = 0; r < reps; ++r) {
        auto t0 = std::chrono::steady_clock::now();
        std::vector<double> values = generate_uniform(A, B, COUNT, rng, unif);
        auto t1 = std::chrono::steady_clock::now();
        checksum += values.front() + values.back();
        double ms = std::chrono::duration<double, std::milli>(t1 - t0).count();
        durations_ms.push_back(ms);
    }

    double total_ms = 0.0;
    for (double d : durations_ms) total_ms += d;
    double mean_ms = total_ms / static_cast<double>(reps);
    double var = 0.0;
    for (double d : durations_ms) {
        double diff = d - mean_ms;
        var += diff * diff;
    }
    double std_ms = std::sqrt(var / static_cast<double>(reps));

    std::vector<double> sorted = durations_ms;
    std::sort(sorted.begin(), sorted.end());
    double median_ms = sorted[sorted.size() / 2];
    if (sorted.size() % 2 == 0) {
        median_ms = 0.5 * (sorted[sorted.size() / 2 - 1] + sorted[sorted.size() / 2]);
    }

    std::cout << std::setprecision(12)
              << "{\n"
              << "  \"implementation\": \"C++\",\n"
              << "  \"task\": \"uniform\",\n"
              << "  \"samples_file\": \"" << samples_path << "\",\n"
              << "  \"reps\": " << reps << ",\n"
              << "  \"mean_ms_per_task\": " << mean_ms << ",\n"
              << "  \"median_ms_per_task\": " << median_ms << ",\n"
              << "  \"std_ms_per_task\": " << std_ms << ",\n"
              << "  \"total_seconds\": " << (total_ms / 1000.0) << ",\n"
              << "  \"checksum\": " << (checksum + sink) << "\n"
              << "}\n";
    return 0;
}
