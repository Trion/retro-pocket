/* Reads header pins 9 and 10 while the emulator plays, and prints the tone heard: one short burst after another.
 * usage: pin_listen [bursts] */
#include <fcntl.h>
#include <math.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <sys/mman.h>
#include <time.h>
#include <unistd.h>
static double us(void) { struct timespec t; clock_gettime(CLOCK_MONOTONIC, &t); return t.tv_sec * 1e6 + t.tv_nsec / 1e3; }
int main(int c, char **v) {
    enum { N = 1600 };
    static double w[2][N], at[N];
    volatile uint8_t *m = mmap(0, 4096, PROT_READ, MAP_SHARED, open("/dev/mem", O_RDWR | O_SYNC), 0xFF530000);
    volatile uint32_t *in = (void *)(m + 0x70);
    if (m == MAP_FAILED) { perror("mem"); return 1; }
    for (int k = 0, K = c > 1 ? atoi(v[1]) : 12; k < K; k++) {
        double t0 = us(), z = 0;
        int n = 0;
        while (n < N && (z = us()) - t0 < 90000) {       /* about 50 us each, with the real time noted (the game takes its share) */
            int h[2] = {0, 0}, r = 0; double e;
            do { for (int j = 0; j < 40; j++, r++) { uint32_t x = *in; h[0] += x >> 26 & 1; h[1] += x >> 27 & 1; } } while ((e = us()) - z < 45);
            if (e - z > 80) continue;                    /* interrupted */
            at[n] = (z + e) / 2 - t0; w[0][n] = (double)h[0] / r; w[1][n++] = (double)h[1] / r;
        }
        printf("%6.0f ms %4d:", fmod(t0 / 1000, 1e6), n);
        for (int q = 0; q < 2; q++) {
            double mean = 0, best = 0, bs = 0, bc = 0; int bf = 0;
            for (int i = 0; i < n; i++) mean += w[q][i] / n;
            for (int f = 200; f <= 3000; f += 5) {
                double s = 0, o = 0;
                for (int i = 0; i < n; i += 1) { double p = 2 * M_PI * f * at[i] * 1e-6; s += (w[q][i] - mean) * sinf(p); o += (w[q][i] - mean) * cosf(p); }
                double A = 2 * hypot(s, o) / n;
                if (A > best) best = A, bf = f, bs = s, bc = o;
            }
            printf("  pin %d %4d Hz level %.3f angle %4.0f", 9 + q, bf, best, atan2(bs, bc) * 57.3);
        }
        printf("\n"); fflush(stdout);
        usleep(50000);
    }
    return 0;
}
