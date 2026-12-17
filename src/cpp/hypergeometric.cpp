// C++ implementation without specialized statistical libraries.
// Variant N = 18:
//   M = 500 parts, D = 5*N = 90 defective,
//   sample size n = 2*N = 36,
//   number of samples = N*20 = 360.
// Algorithm: create an array of 500 parts with 90 marked as "success",
// shuffle it (manual Fisher-Yates using a uniform random number generator),
// take the first 36 elements and count successes.

#include <algorithm>
#include <chrono>
#include <cmath>
#include <cstdint>
#include <fstream>
#include <iomanip>
#include <iostream>
#include <random>
#include <string>
#include <utility>
#include <vector>

static const int N = 18;
static const int TOTAL = 500;
static const int DEFECTIVE = 5 * N;       // 90
static const int SAMPLE_SIZE = 2 * N;     // 36
static const int NUM_SAMPLES = N * 20;    // 360

int draw_hypergeometric(int total, int defective, int sample_size,
                        std::mt19937_64 &rng,
                        std::uniform_real_distribution<double> &unif) {
    std::vector<unsigned char> items(total);
    for (int i = 0; i < total; ++i) {
        items[i] = (i < defective) ? 1 : 0;
    }

    // Manual Fisher-Yates shuffle.
    for (int i = total - 1; i > 0; --i) {
        int j = static_cast<int>(unif(rng) * static_cast<double>(i + 1));
        std::swap(items[i], items[j]);
    }

    int successes = 0;
    for (int i = 0; i < sample_size; ++i) {
        successes += static_cast<int>(items[i]);
    }
    return successes;
}

int main(int argc, char **argv) {
    std::string samples_path = (argc > 1) ? argv[1]
                                          : "results/hypergeometric_cpp.csv";
    long long reps = (argc > 2) ? std::stoll(argv[2]) : 1000;

    std::mt19937_64 rng(20260218ULL);
    std::uniform_real_distribution<double> unif(0.0, 1.0);

    // Generate the required 360 realizations and write them to CSV.
    std::vector<int> samples(NUM_SAMPLES);
    for (int i = 0; i < NUM_SAMPLES; ++i) {
        samples[i] = draw_hypergeometric(TOTAL, DEFECTIVE, SAMPLE_SIZE, rng, unif);
    }
    {
        std::ofstream out(samples_path);
        out << "x\n";
        for (int v : samples) {
            out << v << "\n";
        }
    }

    // Warm-up.
    volatile long long sink = 0;
    for (int i = 0; i < 5; ++i) {
        sink += draw_hypergeometric(TOTAL, DEFECTIVE, SAMPLE_SIZE, rng, unif);
    }

    // Benchmark: one task = generation of 360 hypergeometric samples.
    std::vector<double> durations_ms;
    durations_ms.reserve(static_cast<size_t>(reps));
    long long checksum = 0;

    for (long long r = 0; r < reps; ++r) {
        auto t0 = std::chrono::steady_clock::now();
        long long one_task_sum = 0;
        for (int i = 0; i < NUM_SAMPLES; ++i) {
            one_task_sum += draw_hypergeometric(TOTAL, DEFECTIVE, SAMPLE_SIZE,
                                                rng, unif);
        }
        auto t1 = std::chrono::steady_clock::now();
        checksum += one_task_sum;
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
              << "  \"task\": \"hypergeometric\",\n"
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
