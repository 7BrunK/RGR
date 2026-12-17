#include <cstdio>
#include <cstdlib>
#include <ctime>
#include <cmath>
#include <windows.h>

static const int N = 18;
static const int LEFT = N - 12;
static const int RIGHT = N - 9;
static const int NUM_POINTS = 5000;

int main() {
    SetConsoleOutputCP(65001);
    srand(time(nullptr));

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

    getchar();
    return 0;
}
