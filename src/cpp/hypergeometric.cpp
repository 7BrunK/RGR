#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <cmath>
#include <windows.h>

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

int main() {
    SetConsoleOutputCP(65001);
    srand(time(nullptr));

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

    getchar();
    return 0;
}
