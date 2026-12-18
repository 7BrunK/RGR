#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <cmath>
#include <chrono>
#include <vector>
#include <algorithm>

static const int N = 18;
static const int TOTAL = 500;
static const int DEFECTIVE = 5 * N;
static const int SAMPLE_SIZE = 2 * N;
static const int NUM_SAMPLES = N * 20;

int draw_hypergeometric() {
    int items[TOTAL];
    for (int i = 0; i < TOTAL; ++i)
        items[i] = (i < DEFECTIVE) ? 1 : 0;
    for (int i = TOTAL - 1; i > 0; --i) {
        int j = rand() % (i + 1);
        int tmp = items[i];
        items[i] = items[j];
        items[j] = tmp;
    }
    int s = 0;
    for (int i = 0; i < SAMPLE_SIZE; ++i)
        s += items[i];
    return s;
}

int main(int argc, char** argv) {
    srand(time(nullptr));

    if (argc > 1) {
        const char* samples_path = argv[1];
        long long reps = (argc > 2) ? atoll(argv[2]) : 1000;

        int samples[NUM_SAMPLES];
        for (int i = 0; i < NUM_SAMPLES; ++i)
            samples[i] = draw_hypergeometric();

        FILE* csv = fopen(samples_path, "w");
        fprintf(csv, "x\n");
        for (int i = 0; i < NUM_SAMPLES; ++i)
            fprintf(csv, "%d\n", samples[i]);
        fclose(csv);

        long long checksum = 0;
        for (int i = 0; i < 5; ++i) {
            long long warm = 0;
            for (int j = 0; j < NUM_SAMPLES; ++j)
                warm += draw_hypergeometric();
            checksum += warm;
        }

        std::vector<double> durations_ms;
        durations_ms.reserve(static_cast<size_t>(reps));
        for (long long r = 0; r < reps; ++r) {
            auto t0 = std::chrono::steady_clock::now();
            long long one_task_sum = 0;
            for (int i = 0; i < NUM_SAMPLES; ++i)
                one_task_sum += draw_hypergeometric();
            auto t1 = std::chrono::steady_clock::now();
            checksum += one_task_sum;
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
               "  \"task\": \"hypergeometric\",\n"
               "  \"samples_file\": \"%s\",\n"
               "  \"reps\": %lld,\n"
               "  \"mean_ms_per_task\": %.12g,\n"
               "  \"median_ms_per_task\": %.12g,\n"
               "  \"std_ms_per_task\": %.12g,\n"
               "  \"total_seconds\": %.12g,\n"
               "  \"checksum\": %lld\n"
               "}\n",
               samples_path, reps, mean_ms, median_ms, std_ms,
               total_ms / 1000.0, checksum);
        return 0;
    }

    int samples[NUM_SAMPLES];
    for (int i = 0; i < NUM_SAMPLES; ++i)
        samples[i] = draw_hypergeometric();

    FILE* csv = fopen("hyper_data.csv", "w");
    fprintf(csv, "x\n");
    for (int i = 0; i < NUM_SAMPLES; ++i)
        fprintf(csv, "%d\n", samples[i]);
    fclose(csv);

    double mean_e = 0.0;
    for (int i = 0; i < NUM_SAMPLES; ++i) mean_e += samples[i];
    mean_e /= NUM_SAMPLES;

    double var_e = 0.0;
    for (int i = 0; i < NUM_SAMPLES; ++i) {
        double d = samples[i] - mean_e;
        var_e += d * d;
    }
    var_e /= NUM_SAMPLES;

    double mean_t = (double)SAMPLE_SIZE * DEFECTIVE / TOTAL;
    double var_t = (double)SAMPLE_SIZE * DEFECTIVE / TOTAL * (TOTAL - DEFECTIVE) / TOTAL * (TOTAL - SAMPLE_SIZE) / (TOTAL - 1);

    printf("Гипергеометрическое распределение\n\n");
    printf("M(X) опыт: %.4f, теор: %.4f\n", mean_e, mean_t);
    printf("D(X) опыт: %.4f, теор: %.4f\n", var_e, var_t);
    printf("СКО  опыт: %.4f, теор: %.4f\n", sqrt(var_e), sqrt(var_t));
    printf("\nДанные сохранены в hyper_data.csv\n");

    return 0;
}
