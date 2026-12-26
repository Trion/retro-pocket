/* Game Boy sound chip: two square waves, one wave table, one noise. 48 kHz mono output, four steps per sample.
 * Own code, written from the public hardware description (Pan Docs). */
#include <stdint.h>
#include <string.h>
#define APU_CLOCK 4194304
#define APU_RATE 48000
#define APU_OVER 4

struct apu_ch {
    int on, dac, len, len_on, vol, up, env, env_t, freq, timer, phase;
};
static struct {
    struct apu_ch c[4];
    uint8_t r[0x30];                                     /* FF10..FF3F as written */
    int power, seq, seq_t;                               /* 512 Hz step counter */
    int sweep_on, sweep_t, sweep_neg, shadow;
    unsigned lfsr;
    double step, frac;                                   /* clock cycles per small step */
    float cap;                                           /* output capacitor, removes DC */
} apu;

static int apu_period(int n) {
    struct apu_ch *c = &apu.c[n];
    if (n < 2) return (2048 - c->freq) * 4;
    if (n == 2) return (2048 - c->freq) * 2;
    int d = apu.r[0x12] & 7;
    return (d ? d * 16 : 8) << (apu.r[0x12] >> 4);
}
static void apu_reset(void) {
    memset(&apu, 0, sizeof apu);
    apu.step = (double)APU_CLOCK / (APU_RATE * APU_OVER);
    apu.lfsr = 0x7FFF; apu.power = 1; apu.seq_t = 8192;
    apu.r[0x14] = 0x77; apu.r[0x15] = 0xF3;              /* state after the start-up logo */
    for (int i = 0; i < 4; i++) apu.c[i].timer = 4;
}
static int apu_sweep(void) {                             /* next frequency; too high switches the voice off */
    int d = apu.shadow >> (apu.r[0] & 7), f = apu.r[0] & 8 ? apu.shadow - d : apu.shadow + d;
    if (apu.r[0] & 8) apu.sweep_neg = 1;
    if (f > 2047) apu.c[0].on = 0;
    return f;
}
static void apu_sequencer(void) {
    if (!(apu.seq & 1))
        for (int i = 0; i < 4; i++) {
            struct apu_ch *c = &apu.c[i];
            if (c->len_on && c->len && !--c->len) c->on = 0;
        }
    if ((apu.seq & 3) == 2 && apu.sweep_t && !--apu.sweep_t) {
        int p = apu.r[0] >> 4 & 7;
        apu.sweep_t = p ? p : 8;
        if (apu.sweep_on && p) {
            int f = apu_sweep();
            if (f < 2048 && (apu.r[0] & 7)) { apu.c[0].freq = apu.shadow = f; apu_sweep(); }
        }
    }
    if (apu.seq == 7)
        for (int i = 0; i < 4; i++) {
            struct apu_ch *c = &apu.c[i];
            if (i == 2 || !c->env || --c->env_t > 0) continue;
            c->env_t = c->env;
            if (c->up ? c->vol < 15 : c->vol > 0) c->vol += c->up ? 1 : -1;
        }
    apu.seq = (apu.seq + 1) & 7;
}
static uint8_t apu_read(uint16_t a) {
    static const uint8_t or[0x20] = {0x80, 0x3F, 0, 0xFF, 0xBF, 0xFF, 0x3F, 0, 0xFF, 0xBF, 0x7F, 0xFF, 0x9F, 0xFF, 0xBF,
        0xFF, 0xFF, 0, 0, 0xBF, 0, 0, 0x70, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF, 0xFF};
    int i = a - 0xFF10;
    if (i < 0 || i > 0x2F) return 0xFF;
    if (i == 0x16) return apu.power << 7 | 0x70 | apu.c[3].on << 3 | apu.c[2].on << 2 | apu.c[1].on << 1 | apu.c[0].on;
    return i < 0x20 ? apu.r[i] | or[i] : apu.r[i];
}
static void apu_write(uint16_t a, uint8_t v) {
    int i = a - 0xFF10;
    if (i < 0 || i > 0x2F) return;
    if (i >= 0x20) { apu.r[i] = v; return; }             /* wave table */
    if (i == 0x16) {                                     /* main switch */
        if (apu.power && !(v & 0x80)) {
            memset(apu.r, 0, 0x20);
            for (int k = 0; k < 4; k++) { int l = apu.c[k].len; memset(&apu.c[k], 0, sizeof apu.c[k]); apu.c[k].len = l; apu.c[k].timer = 4; }
        } else if (!apu.power && (v & 0x80)) apu.seq = 0;
        apu.power = v >> 7;
        return;
    }
    if (!apu.power) return;
    uint8_t old = apu.r[i];
    apu.r[i] = v;
    if (i >= 0x14) return;
    int n = i / 5;
    struct apu_ch *c = &apu.c[n];
    switch (i % 5) {
    case 0:
        if (n == 0 && (old & 8) && !(v & 8) && apu.sweep_neg) c->on = 0;
        if (n == 2 && !(c->dac = v >> 7)) c->on = 0;
        break;
    case 1: c->len = n == 2 ? 256 - v : 64 - (v & 63); break;
    case 2:
        if (n == 2) break;
        if (c->on && !(old & 7) && (v & 8)) c->vol = (c->vol + 1) & 15;      /* volume trick used by some music */
        if (!(c->dac = (v & 0xF8) != 0)) c->on = 0;
        break;
    case 3: if (n < 3) c->freq = (c->freq & 0x700) | v; break;
    case 4:
        if (n < 3) c->freq = (c->freq & 0xFF) | (v & 7) << 8;
        if ((v & 0x40) && !c->len_on && (apu.seq & 1) && c->len && !--c->len && !(v & 0x80)) c->on = 0;
        c->len_on = v >> 6 & 1;
        if (!(v & 0x80)) break;
        c->on = c->dac;
        if (!c->len) c->len = (n == 2 ? 256 : 64) - (c->len_on && (apu.seq & 1));
        c->timer = apu_period(n);
        if (n == 2) { c->phase = 0; break; }
        uint8_t e = apu.r[n * 5 + 2];
        c->vol = e >> 4; c->up = e >> 3 & 1; c->env = e & 7; c->env_t = c->env ? c->env : 8;
        if (n == 3) apu.lfsr = 0x7FFF;
        if (n == 0) {
            int p = apu.r[0] >> 4 & 7;
            apu.shadow = c->freq; apu.sweep_t = p ? p : 8; apu.sweep_neg = 0;
            apu.sweep_on = p || (apu.r[0] & 7);
            if (apu.r[0] & 7) apu_sweep();
        }
    }
}
static float apu_small(int cyc) {                        /* run all voices for some cycles, return the mix */
    static const uint8_t duty[4] = {0x80, 0x81, 0xE1, 0x7E};
    if (!apu.power) return 0;
    if ((apu.seq_t -= cyc) <= 0) { apu.seq_t += 8192; apu_sequencer(); }
    float s = 0;
    int pan = apu.r[0x15], lv = (apu.r[0x14] >> 4 & 7) + 1, rv = (apu.r[0x14] & 7) + 1;
    for (int n = 0; n < 4; n++) {
        struct apu_ch *c = &apu.c[n];
        if (!c->dac) continue;
        int d = 0;
        if (c->on) {
            c->timer -= cyc;
            if (c->timer <= 0) {
                int p = apu_period(n);
                do {
                    c->timer += p;
                    if (n < 3) c->phase++;
                    else if (apu.r[0x12] >> 4 < 14) {
                        unsigned b = (apu.lfsr ^ apu.lfsr >> 1) & 1;
                        apu.lfsr = apu.lfsr >> 1 | b << 14;
                        if (apu.r[0x12] & 8) apu.lfsr = (apu.lfsr & ~64u) | b << 6;
                    }
                } while (c->timer <= 0);
            }
            if (n < 2) d = duty[apu.r[n * 5 + 1] >> 6] >> (c->phase & 7) & 1 ? c->vol : 0;
            else if (n == 2) {
                int w = apu.r[0x20 + (c->phase >> 1 & 15)], l = apu.r[0xC] >> 5 & 3;
                w = c->phase & 1 ? w & 15 : w >> 4;
                d = l ? w >> (l - 1) : 0;
            } else d = apu.lfsr & 1 ? 0 : c->vol;
        }
        float a = 1 - d / 7.5f;
        s += a * ((pan >> (4 + n) & 1) * lv + (pan >> n & 1) * rv);
    }
    return s * (1 / 64.0f);                              /* four voices, two sides, eight volume steps: -1..1 */
}
static int apu_render(float *o, double cycles, int max) { /* returns the number of samples made */
    static double left; static int sub; static float acc;
    int n = 0;
    left += cycles;
    while (left >= apu.step && n < max) {
        apu.frac += apu.step; left -= apu.step;
        int c = (int)apu.frac; apu.frac -= c;
        acc += apu_small(c);
        if (++sub < APU_OVER) continue;
        float x = acc / APU_OVER, y = x - apu.cap;
        apu.cap = x - y * 0.99634f;
        o[n++] = y; sub = 0; acc = 0;
    }
    return n;
}
