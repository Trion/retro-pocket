/* Plays a 440 Hz tone through the RV1103's own digital audio output (AUD_DSM on header pins 9 and 10)
 * and checks it by reading the two pins back. Nothing is changed after a reboot. usage: dsm_test [rate [mode]] */
#include <fcntl.h>
#include <math.h>
#include <pthread.h>
#include <sound/asound.h>
#include <stdint.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/mman.h>
#include <time.h>
#include <unistd.h>
static int mem;
static volatile uint32_t *reg(uint32_t a) {
    static struct { uint32_t p; void *v; } m[16];
    for (int i = 0; i < 16; i++) {
        if (m[i].p == (a & ~4095u) && m[i].v) return (volatile uint32_t *)((char *)m[i].v + (a & 4095));
        if (!m[i].v) {
            m[i].p = a & ~4095u;
            m[i].v = mmap(0, 4096, PROT_READ | PROT_WRITE, MAP_SHARED, mem, m[i].p);
            if (m[i].v == MAP_FAILED) { perror("mmap"); exit(1); }
            return (volatile uint32_t *)((char *)m[i].v + (a & 4095));
        }
    }
    exit(1);
}
#define D(o) (*reg(0xFF340000 + (o)))
static void upd(int o, uint32_t m, uint32_t v) { D(o) = (D(o) & ~m) | v; }
static struct snd_interval *iv(struct snd_pcm_hw_params *p, int n) { return &p->intervals[n - SNDRV_PCM_HW_PARAM_FIRST_INTERVAL]; }
static void set(struct snd_pcm_hw_params *p, int n, unsigned v) { iv(p, n)->min = iv(p, n)->max = v; iv(p, n)->integer = 1; }
static int pcm, rate = 192000;
static volatile int stop;
static double f0 = 440;
static void *play(void *x) {
    static int16_t b[2048];
    double ph = 0;
    while (!stop) {
        for (int i = 0; i < 1024; i++) { b[2 * i] = b[2 * i + 1] = 16000 * sin(ph); ph += 2 * M_PI * f0 / rate; }
        struct snd_xferi t = {.buf = b, .frames = 1024};
        if (ioctl(pcm, SNDRV_PCM_IOCTL_WRITEI_FRAMES, &t) < 0) { ioctl(pcm, SNDRV_PCM_IOCTL_PREPARE); }
    }
    return 0;
}
int main(int c, char **v) {
    if (c > 1) rate = atoi(v[1]);
    mem = open("/dev/mem", O_RDWR | O_SYNC);
    pcm = open("/dev/snd/pcmC0D0p", O_RDWR);
    if (mem < 0 || pcm < 0) { perror("open"); return 1; }
    struct snd_pcm_hw_params p;
    memset(&p, 0, sizeof p);
    for (int i = 0; i <= SNDRV_PCM_HW_PARAM_LAST_MASK; i++) memset(&p.masks[i], 0xFF, sizeof p.masks[i]);
    for (int i = 0; i <= SNDRV_PCM_HW_PARAM_LAST_INTERVAL - SNDRV_PCM_HW_PARAM_FIRST_INTERVAL; i++) p.intervals[i].max = ~0u;
    p.rmask = ~0u;
    memset(&p.masks[0], 0, sizeof p.masks[0]); p.masks[0].bits[0] = 1 << SNDRV_PCM_ACCESS_RW_INTERLEAVED;
    memset(&p.masks[1], 0, sizeof p.masks[1]); p.masks[1].bits[0] = 1 << SNDRV_PCM_FORMAT_S16_LE;
    set(&p, SNDRV_PCM_HW_PARAM_CHANNELS, 2); set(&p, SNDRV_PCM_HW_PARAM_RATE, rate);
    set(&p, SNDRV_PCM_HW_PARAM_PERIOD_SIZE, 1024); set(&p, SNDRV_PCM_HW_PARAM_PERIODS, 4);
    if (ioctl(pcm, SNDRV_PCM_IOCTL_HW_PARAMS, &p) < 0) { perror("hw_params"); return 1; }
    ioctl(pcm, SNDRV_PCM_IOCTL_PREPARE);
    pthread_t t;
    pthread_create(&t, 0, play, 0);
    usleep(200000);
    printf("i2s CKR %08x CLKDIV %08x XFER %08x\n", *reg(0xFFAE0008), *reg(0xFFAE0038), *reg(0xFFAE001C));
    *reg(0xFF3B2818) = 0x00060000;                       /* clocks PCLK_DSM, MCLK_DSM on (gate con 6, bits 2 and 1) */
    printf("dsm version %08x\n", D(0x380));
    int mclk = 256 * rate, srt = rate <= 12000 ? 0 : rate <= 24000 ? 1 : rate <= 48000 ? 2 : rate <= 96000 ? 3 : 4;
    int sclk = mclk % 11025 ? 6144000 : 5644800;
    *reg(0xFF538018) = 0xFF007700;                       /* pins 9, 10 = AUD_DSM */
    uint32_t xfer = *reg(0xFFAE001C);
    *reg(0xFFAE001C) = 0; usleep(2000);                  /* stop i2s0 while its clock source changes */
    *reg(0xFFAE0024) = 3; usleep(1000);
    *reg(0xFF3B2A18) = 0x00020002; usleep(100); *reg(0xFF3B2A18) = 0x00020000;   /* reset the audio block */
    *reg(0xFF000004) = 1u << 24 | 1u << 8;               /* i2s0 <-> digital codec */
    *reg(0xFFAE0008) |= 1u << 27;                        /* i2s0 takes the bit clock from it */
    D(0x154) = mclk / sclk - 1;
    upd(0x14C, 0x3D, 0x3D);
    D(0x160) = mclk / (64 * rate) - 1;
    upd(0x314, 0xC, 0); upd(0x318, 0xE, 0);
    upd(0x184, 0x1C, srt << 2);
    upd(0x30C, 0x1F, 15);
    upd(0x168, 0x48, 0x48);
    upd(0x31C, 2, 2);
    upd(0x000, 8, 8);
    upd(0x148, 0x11, 0x11);
    *reg(0xFFAE001C) = xfer; usleep(10000);
    printf("i2s now CKR %08x XFER %08x INTSR %08x FIFO %08x\n", *reg(0xFFAE0008), *reg(0xFFAE001C), *reg(0xFFAE0018), *reg(0xFFAE000C));
    uint32_t f1 = *reg(0xFFAE000C); usleep(3000); printf("fifo %08x -> %08x\n", f1, *reg(0xFFAE000C));
    { int m = c > 2 ? atoi(v[2]) : 16;                   /* needed: with 0 the pins stay still after power-on */
      upd(0x168, 0x37, m); printf("pwm mode bits %02x\n", m); }
    usleep(300000);
    for (int i = 0; i < 0x1F0; i += 4) if (i >= 0x140 || !i) printf("%03x:%x ", i, D(i));
    printf("\n");
    for (int k = 0; k < 3; k++) {
        f0 = (double[]){440, 1000, 0}[k];
        usleep(200000);
        enum { N = 1000 };                               /* 50 us windows */
        static double w[2][N];
        volatile uint32_t *in = reg(0xFF530070);
        struct timespec a, b;
        clock_gettime(CLOCK_MONOTONIC, &a);
        long total = 0, edges = 0; uint32_t last = 0;
        for (int i = 0; i < N; i++) {
            int n = 0, h9 = 0, h10 = 0; double el;
            do {
                for (int j = 0; j < 40; j++) { uint32_t r = *in; h9 += r >> 26 & 1; h10 += r >> 27 & 1; n++; edges += (r ^ last) >> 26 & 1; last = r; }
                clock_gettime(CLOCK_MONOTONIC, &b);
                el = (b.tv_sec - a.tv_sec) * 1e6 + (b.tv_nsec - a.tv_nsec) / 1e3;
            } while (el < (i + 1) * 50.0);
            w[0][i] = (double)h9 / n; w[1][i] = (double)h10 / n; total += n;
        }
        printf("tone %.0f Hz: %ld reads, %ld changes\n", f0, total, edges);
        for (int q = 0; q < 2; q++) {
            double m = 0, best = 0, tot = 0; int bf = 0;
            for (int i = 0; i < N; i++) m += w[q][i] / N;
            for (int i = 0; i < N; i++) tot += (w[q][i] - m) * (w[q][i] - m) / N;
            for (int f = 100; f <= 5000; f += 20) {
                double s = 0, co = 0;
                for (int i = 0; i < N; i++) { double z = 2 * M_PI * f * i * 50e-6; s += (w[q][i] - m) * sin(z); co += (w[q][i] - m) * cos(z); }
                double A = 2 * hypot(s, co) / N;
                if (A > best) best = A, bf = f;
            }
            printf("  pin %d: mean %.3f, strongest %d Hz amplitude %.3f, rms %.3f\n", 9 + q, m, bf, best, sqrt(tot));
        }
    }
    stop = 1; pthread_join(t, 0);
    *reg(0xFF538018) = 0xFF000000;                       /* pins back to plain GPIO */
    upd(0x31C, 2, 0); upd(0x148, 0x11, 0); *reg(0xFFAE0008) &= ~(1u << 27); *reg(0xFF000004) = 1u << 24;
    return 0;
}
