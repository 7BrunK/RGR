#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <cmath>
#include <chrono>
#include <vector>
#include <algorithm>

static const int N = 18;
static const int LEFT = N - 12;
static const int RIGHT = N - 9;
static const int NUM_POINTS = 5000;

int main(int argc, char** argv) {
    srand(time(nullptr));

    if (argc > 1) {
        const char* samples_path = argv[1];
        long long reps = (argc > 2) ? atoll(argv[2]) : 20000;

        double samples[NUM_POINTS];
        for (int i = 0; i < NUM_POINTS; ++i)
            samples[i] = LEFT + (double)rand() / RAND_MAX * (RIGHT - LEFT);

        FILE* csv = fopen(samples_path, "w");
        fprintf(csv, "x\n");
        for (int i = 0; i < NUM_POINTS; ++i)
            fprintf(csv, "%.6f\n", samples[i]);
        fclose(csv);

        double checksum = 0.0;
        for (int w = 0; w < 5; ++w) {
            for (int i = 0; i < NUM_POINTS; ++i)
                samples[i] = LEFT + (double)rand() / RAND_MAX * (RIGHT - LEFT);
            checksum += samples[0] + samples[NUM_POINTS - 1];
        }

        std::vector<double> durations_ms;
        durations_ms.reserve(static_cast<size_t>(reps));
        for (long long r = 0; r < reps; ++r) {
            auto t0 = std::chrono::steady_clock::now();
            for (int i = 0; i < NUM_POINTS; ++i)
                samples[i] = LEFT + (double)rand() / RAND_MAX * (RIGHT - LEFT);
            auto t1 = std::chrono::steady_clock::now();
            checksum += samples[0] + samples[NUM_POINTS - 1];
            durations_ms.push_back(
                std::chrono::duration<double, std::milli>(t1 - t0).count());
        }

        double total_ms = 0.0;
        for (double d : durations_ms) total_ms += d;
        double mean_ms = total_ms / static_cast<double>(reps);
        double var = 0.0;
        for (double d : durations_ms) {
            double diff = d - mean_ms;
            var += diff * diff;
        }
        double std_ms = sqrt(var / static_cast<double>(reps));

        std::vector<double> sorted = durations_ms;
        std::sort(sorted.begin(), sorted.end());
        double median_ms = sorted[sorted.size() / 2];
        if (sorted.size() % 2 == 0) {
            median_ms = 0.5 * (sorted[sorted.size() / 2 - 1] +
                               sorted[sorted.size() / 2]);
        }

        printf("{\n"
               "  \"implementation\": \"C++\",\n"
               "  \"task\": \"uniform\",\n"
               "  \"samples_file\": \"%s\",\n"
               "  \"reps\": %lld,\n"
               "  \"mean_ms_per_task\": %.12g,\n"
               "  \"median_ms_per_task\": %.12g,\n"
               "  \"std_ms_per_task\": %.12g,\n"
               "  \"total_seconds\": %.12g,\n"
               "  \"checksum\": %.12g\n"
               "}\n",
               samples_path, reps, mean_ms, median_ms, std_ms,
               total_ms / 1000.0, checksum);
        return 0;
    }

    double samples[NUM_POINTS];
    double sum = 0.0, sum2 = 0.0;

    for (int i = 0; i < NUM_POINTS; ++i) {
        samples[i] = LEFT + (double)rand() / RAND_MAX * (RIGHT - LEFT);
        sum += samples[i];
        sum2 += samples[i] * samples[i];
    }

    FILE* csv = fopen("uniform_data.csv", "w");
    fprintf(csv, "x\n");
    for (int i = 0; i < NUM_POINTS; ++i)
        fprintf(csv, "%.6f\n", samples[i]);
    fclose(csv);

    double mean_e = sum / NUM_POINTS;
    double var_e = sum2 / NUM_POINTS - mean_e * mean_e;
    double std_e = sqrt(var_e);

    double mean_t = (LEFT + RIGHT) / 2.0;
    double var_t = (double)(RIGHT - LEFT) * (RIGHT - LEFT) / 12.0;
    double std_t = sqrt(var_t);

    printf("Равномерное распределение на [%d, %d]\n\n", LEFT, RIGHT);
    printf("M(X) опыт: %.4f, теор: %.4f\n", mean_e, mean_t);
    printf("D(X) опыт: %.4f, теор: %.4f\n", var_e, var_t);
    printf("СКО  опыт: %.4f, теор: %.4f\n", std_e, std_t);
    printf("\nДанные сохранены в uniform_data.csv\n");

    return 0;
}
