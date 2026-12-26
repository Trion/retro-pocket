/* Game sound -> RV1103's own digital audio output (AUD_DSM, header pins 9 and 10) -> amplifier.
 * The PCM device runs at 192 kHz; every 48 kHz sample becomes four. Writes never block the game. */
#include "apu.h"
#include <errno.h>
#include <sound/asound.h>
enum { UP4 = 4, PCM_RATE = APU_RATE * UP4, PERIOD = 1024, PERIODS = 16, SND_AHEAD = PCM_RATE / 25 }; /* keep 40 ms ready */
static int pcm = -1, snd_vol = 6, snd_breaks;
static float snd_buf[2048], snd_last, snd_peak;
static int snd_n, snd_live;
static double snd_at;
#define DSM(o) (*reg(0xFF340000 + (o)))
static void dsm(int o, uint32_t m, uint32_t v) { DSM(o) = (DSM(o) & ~m) | v; }

static void snd_silence(int frames) {
    static int16_t z[2 * PERIOD];
    for (; frames > 0; frames -= PERIOD) {
        struct snd_xferi t = {.buf = z, .frames = frames < PERIOD ? frames : PERIOD};
        ioctl(pcm, SNDRV_PCM_IOCTL_WRITEI_FRAMES, &t);
    }
}
static int snd_open(void) {
    struct snd_pcm_hw_params p;
    int f = open("/proc/asound/card0/pcm0p/sub0/prealloc", O_WRONLY);       /* 16 KB is only 21 ms; ask for 64 KB */
    if (f >= 0) { if (write(f, "64\n", 3) < 0) perror("sound buffer"); close(f); }
    if ((pcm = open("/dev/snd/pcmC0D0p", O_RDWR | O_NONBLOCK)) < 0) { perror("sound"); return -1; }
    memset(&p, 0, sizeof p);
    for (int i = 0; i <= SNDRV_PCM_HW_PARAM_LAST_MASK; i++) memset(&p.masks[i], 0xFF, sizeof p.masks[i]);
    for (int i = 0; i <= SNDRV_PCM_HW_PARAM_LAST_INTERVAL - SNDRV_PCM_HW_PARAM_FIRST_INTERVAL; i++) p.intervals[i].max = ~0u;
    p.rmask = ~0u;
    memset(&p.masks[0], 0, sizeof p.masks[0]); p.masks[0].bits[0] = 1 << SNDRV_PCM_ACCESS_RW_INTERLEAVED;
    memset(&p.masks[1], 0, sizeof p.masks[1]); p.masks[1].bits[0] = 1 << SNDRV_PCM_FORMAT_S16_LE;
    static const int k[4][2] = {{SNDRV_PCM_HW_PARAM_CHANNELS, 2}, {SNDRV_PCM_HW_PARAM_RATE, PCM_RATE},
        {SNDRV_PCM_HW_PARAM_PERIOD_SIZE, PERIOD}, {SNDRV_PCM_HW_PARAM_PERIODS, PERIODS}};
    for (int i = 0; i < 4; i++) {
        struct snd_interval *v = &p.intervals[k[i][0] - SNDRV_PCM_HW_PARAM_FIRST_INTERVAL];
        v->min = v->max = k[i][1]; v->integer = 1;
    }
    if (ioctl(pcm, SNDRV_PCM_IOCTL_HW_PARAMS, &p) < 0) { perror("sound settings"); close(pcm); pcm = -1; return -1; }
    ioctl(pcm, SNDRV_PCM_IOCTL_PREPARE);
    snd_silence(SND_AHEAD);
    ioctl(pcm, SNDRV_PCM_IOCTL_START);

    /* same register steps as dsm_test.c, which was measured on the board */
    *reg(0xFF3B2818) = 0x00060000;                       /* clocks PCLK_DSM, MCLK_DSM on (gate con 6, bits 2 and 1) */
    int mclk = 256 * PCM_RATE;
    *reg(0xFF538018) = 0xFF007700;                       /* pins 9, 10 = AUD_DSM */
    uint32_t x = *reg(0xFFAE001C);
    *reg(0xFFAE001C) = 0; usleep(2000);                  /* stop i2s0 while its clock source changes */
    *reg(0xFFAE0024) = 3; usleep(1000);
    *reg(0xFF3B2A18) = 0x00020002; usleep(100); *reg(0xFF3B2A18) = 0x00020000;
    *reg(0xFF000004) = 1u << 24 | 1u << 8;               /* i2s0 <-> digital codec */
    *reg(0xFFAE0008) |= 1u << 27;
    DSM(0x154) = mclk / 6144000 - 1;
    dsm(0x14C, 0x3D, 0x3D);
    DSM(0x160) = mclk / (64 * PCM_RATE) - 1;
    dsm(0x314, 0xC, 0); dsm(0x318, 0xE, 0);
    dsm(0x184, 0x1C, 4 << 2);
    dsm(0x30C, 0x1F, 15);
    dsm(0x168, 0x7F, 0x58);                              /* 0x10 = PWM mode 0; without it the pins stay still after power-on */
    dsm(0x31C, 2, 2);
    dsm(0x000, 8, 8);
    dsm(0x148, 0x11, 0x11);
    *reg(0xFFAE001C) = x;
    out(0xFF530004, 0xFF53000C, 6, 1);                   /* pin 5, GPIO1_C6: amplifier on */
    *reg(0xFF538014) = 0x0F000000;
    return 0;
}
static void snd_close(void) {
    if (pcm < 0) return;
    out(0xFF530004, 0xFF53000C, 6, 0);                   /* amplifier off first: no pop */
    usleep(5000);
    ioctl(pcm, SNDRV_PCM_IOCTL_DROP);
    *reg(0xFF538018) = 0xFF000000;
    dsm(0x31C, 2, 0); dsm(0x148, 0x11, 0);
    *reg(0xFFAE0008) &= ~(1u << 27); *reg(0xFF000004) = 1u << 24;
    close(pcm); pcm = -1;
}
static void snd_upto(double pos) {
    if (!snd_live || pos <= snd_at) return;
    snd_n += apu_render(snd_buf + snd_n, pos - snd_at, 2048 - snd_n);
    snd_at = pos;
}
/* one picture's worth of samples to the sound device; returns how many 192 kHz samples now wait there */
static long snd_frame(void) {
    static int16_t o[2048 * UP4 * 2];
    snd_upto(LCD_FRAME_CYCLES);
    float g = snd_vol * snd_vol * (30000 / 100.0f);
    int16_t *q = o;
    for (int i = 0; i < snd_n; i++) {
        float x = snd_buf[i], d;
        if (x > snd_peak) snd_peak = x;
        x *= g; x = x > 32000 ? 32000 : x < -32000 ? -32000 : x;
        d = (x - snd_last) / UP4;
        for (int k = 1; k <= UP4; k++, q += 2) q[0] = q[1] = (int16_t)(snd_last + d * k);
        snd_last = x;
    }
    struct snd_xferi t = {.buf = o, .frames = snd_n * UP4};
    snd_n = 0; snd_at = 0;
    if (ioctl(pcm, SNDRV_PCM_IOCTL_WRITEI_FRAMES, &t) < 0 && errno == EPIPE) {      /* ran dry: refill and go on */
        snd_breaks++;
        ioctl(pcm, SNDRV_PCM_IOCTL_PREPARE);
        snd_silence(SND_AHEAD - PCM_RATE / 60);
        ioctl(pcm, SNDRV_PCM_IOCTL_WRITEI_FRAMES, &t);
        ioctl(pcm, SNDRV_PCM_IOCTL_START);
    }
    long w = SND_AHEAD;
    ioctl(pcm, SNDRV_PCM_IOCTL_DELAY, &w);
    return w;
}
