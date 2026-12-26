/* gbfox: Game Boy on the Luckfox Pico (RV1103) with a 240x240 ST7789 on /dev/fb0.
 * Emulator core: Peanut-GB (MIT). usage: gbfox [-s] [-a] [-v] [-t seconds] [-p dump] rom.gb [more.gb ...]
 * -s sends the picture straight over /dev/spidev0.0 (12 bit colour, own thread, 60 pictures/s)
 * instead of the slower /dev/fb0 driver.
 * -a plays the sound on header pins 9 and 10 (sound.h, apu.h). Volume: VOL+ / VOL- or Select + Up / Down.
 * MENU held for 0.7 s, or Start+Select held for 1.5 s = next game. Battery saves go to rom.gb.sav */
#include <stdint.h>
static uint8_t audio_read(uint16_t a);
static void audio_write(uint16_t a, uint8_t v);
#define ENABLE_SOUND 1
#define ENABLE_LCD 1
#define PEANUT_GB_12_COLOUR 0
#include "peanut_gb.h"
#include "apu_time.h"
#include <fcntl.h>
#include <signal.h>
#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <sys/ioctl.h>
#include <sys/mman.h>
#include <linux/fb.h>
#include <linux/spi/spidev.h>
#include <pthread.h>
#include <time.h>
#include <unistd.h>

enum { W = 240, H = 216, TOP = 12, FRAME_NS = 16742706 };
static uint8_t *rom, ram[128 * 1024];
static size_t rom_len, ram_len;
static int ram_dirty;
static uint8_t *fb;
static int stride;
static volatile sig_atomic_t quit;
static uint16_t prev[W];
static int direct;                                       /* 1 = -s */
static uint16_t pal[4] = {0xE7DA, 0x8E0E, 0x334A, 0x08C4};   /* classic soft green */

static uint8_t rd(struct gb_s *g, const uint_fast32_t a) { return a < rom_len ? rom[a] : 0xFF; }
static uint8_t rrd(struct gb_s *g, const uint_fast32_t a) { return a < sizeof ram ? ram[a] : 0xFF; }
static void rwr(struct gb_s *g, const uint_fast32_t a, const uint8_t v) {
    if (a < sizeof ram && ram[a] != v) ram[a] = v, ram_dirty = 1;
}
static void err(struct gb_s *g, const enum gb_error_e e, const uint16_t a) {
    fprintf(stderr, "emulator error %d at %04x\n", e, a);
    quit = 2;
}
static uint16_t mask = 0xF7DE;                           /* 0xEEE for 12 bit */
static inline uint16_t mix(uint16_t a, uint16_t b) { return ((a ^ b) & mask) / 2 + (a & b); }
enum { RB = W * 3 / 2 };                                 /* bytes per 12-bit row */
static uint8_t cur[H][RB];
static int lo = H, hi = -1;                              /* changed rows not sent yet */
static void put(int y, const uint16_t *p) {              /* unchanged rows cost no screen time */
    if (direct) {
        uint8_t b[RB];
        for (int i = 0, o = 0; i < W; i += 2, o += 3) {
            b[o] = p[i] >> 4; b[o + 1] = p[i] << 4 | p[i + 1] >> 8; b[o + 2] = p[i + 1];
        }
        if (memcmp(cur[y], b, RB)) {
            memcpy(cur[y], b, RB);
            if (y < lo) lo = y;
            if (y > hi) hi = y;
        }
        return;
    }
    uint8_t *d = fb + (TOP + y) * stride;
    if (memcmp(d, p, W * 2)) memcpy(d, p, W * 2);
}
static void line(struct gb_s *g, const uint8_t *px, const uint_fast8_t y) {   /* 160x144 -> 240x216 */
    uint16_t r[W], m[W];
    for (int i = 0, o = 0; i < 160; i += 2, o += 3) {
        uint16_t a = pal[px[i] & 3], b = pal[px[i + 1] & 3];
        r[o] = a; r[o + 1] = mix(a, b); r[o + 2] = b;
    }
    int t = y / 2 * 3;
    if (y & 1) {
        for (int i = 0; i < W; i++) m[i] = mix(prev[i], r[i]);
        put(t + 1, m); put(t + 2, r);
    } else {
        memcpy(prev, r, sizeof r);
        put(t, r);
    }
}

/* ---- buttons: straight from the chip's registers, internal pull-ups, pressed = 0 ---- */
struct pin { uint32_t mux; int ms; uint32_t dir; int db; uint32_t in; int ib; uint32_t pull; int ps; int key; };
enum { VOL_UP = 0x100, VOL_DN = 0x200, MENU = 0x400, NPINS = 11 };
static const struct pin pins[NPINS] = {
    {0xFF538014, 12, 0xFF53000C, 7, 0xFF530070, 23, 0xFF5381C8, 14, JOYPAD_UP},
    {0xFF568004, 8, 0xFF560008, 6, 0xFF560070, 6, 0xFF568070, 12, JOYPAD_DOWN},
    {0xFF568008, 4, 0xFF560008, 9, 0xFF560070, 9, 0xFF568074, 2, JOYPAD_LEFT},
    {0xFF568000, 12, 0xFF560008, 3, 0xFF560070, 3, 0xFF568070, 6, JOYPAD_RIGHT},
    {0xFF538018, 4, 0xFF53000C, 9, 0xFF530070, 25, 0xFF5381CC, 2, JOYPAD_A},
    {0xFF568008, 0, 0xFF560008, 8, 0xFF560070, 8, 0xFF568074, 0, JOYPAD_B},
    {0xFF568000, 8, 0xFF560008, 2, 0xFF560070, 2, 0xFF568070, 4, JOYPAD_SELECT},
    {0xFF568004, 0, 0xFF560008, 4, 0xFF560070, 4, 0xFF568070, 8, JOYPAD_START},
    {0xFF538014, 4, 0xFF53000C, 5, 0xFF530070, 21, 0xFF5381C8, 10, VOL_UP},      /* only on the PCB: pins 6, 7, 19 */
    {0xFF538014, 0, 0xFF53000C, 4, 0xFF530070, 20, 0xFF5381C8, 8, VOL_DN},
    {0xFF538018, 0, 0xFF53000C, 8, 0xFF530070, 24, 0xFF5381CC, 0, MENU},
};
static volatile uint32_t *reg(uint32_t a) {
    static struct { uint32_t page; volatile uint8_t *p; } m[16];
    static int fd = -1;
    if (fd < 0 && (fd = open("/dev/mem", O_RDWR | O_SYNC)) < 0) { perror("/dev/mem"); exit(1); }
    for (int i = 0; i < 16; i++) {
        if (!m[i].p) {
            m[i].page = a & ~0xFFFu;
            m[i].p = mmap(0, 4096, PROT_READ | PROT_WRITE, MAP_SHARED, fd, (off_t)m[i].page);
            if (m[i].p == MAP_FAILED) { perror("mmap"); exit(1); }
        }
        if (m[i].page == (a & ~0xFFFu)) return (volatile uint32_t *)(m[i].p + (a & 0xFFF));
    }
    exit(1);
}
static void buttons_init(void) {
    for (int i = 0; i < NPINS; i++) {
        const struct pin *p = &pins[i];
        *reg(p->dir) = 1u << (p->db + 16);
        *reg(p->mux) = 7u << (p->ms + 16);
        *reg(p->pull) = 3u << (p->ps + 16) | 1u << p->ps;
    }
}
static int buttons(void) {                           /* Peanut-GB style: 1 = released */
    int v = 0x7FF;
    for (int i = 0; i < NPINS; i++)
        if (!(*reg(pins[i].in) >> pins[i].ib & 1)) v &= ~pins[i].key;
    return v;
}

static int64_t now(void);
/* ---- ST7789 directly over spidev; DC, RST and backlight through the pin registers ---- */
static int spi = -1;
static void out(uint32_t data, uint32_t dir, int bit, int v) {
    *reg(data) = 1u << (bit + 16) | (uint32_t)v << bit;
    *reg(dir) = 1u << (bit + 16) | 1u << bit;
}
#include "sound.h"
static struct gb_s gb;
static uint8_t audio_read(uint16_t a) { snd_upto(apu_time(&gb)); return apu_read(a); }
static void audio_write(uint16_t a, uint8_t v) { snd_upto(apu_time(&gb)); apu_write(a, v); }
static const char *vol_file = "/root/retro/volume";
static void dc(int v) { *reg(0xFF530000) = 1u << 18 | (uint32_t)v << 2; __sync_synchronize(); (void)*reg(0xFF530000); }
static void xfer(const uint8_t *p, size_t n) {
    while (n && !(quit & 4)) {
        struct spi_ioc_transfer t = {.tx_buf = (uintptr_t)p, .len = n > 4096 ? 4096 : n, .speed_hz = 50000000, .bits_per_word = 8};
        if (ioctl(spi, SPI_IOC_MESSAGE(1), &t) < 0) { perror("spi"); quit = 6; return; }
        p += t.len; n -= t.len;
    }
}
static void cmd(uint8_t c, const char *hex) {
    uint8_t d[16];
    size_t n = 0;
    for (unsigned v; hex && sscanf(hex + n * 3, "%2x", &v) == 1 && n < 16; ) { d[n++] = v; if (!hex[n * 3 - 1]) break; }
    dc(0); xfer(&c, 1); dc(1);
    if (n) xfer(d, n);
}
static void window(int y0, int y1) {
    uint8_t c = 0x2A, x[4] = {0, 0, 0, W - 1}, y[4] = {y0 >> 8, y0, y1 >> 8, y1};
    dc(0); xfer(&c, 1); dc(1); xfer(x, 4);
    c = 0x2B; dc(0); xfer(&c, 1); dc(1); xfer(y, 4);
    c = 0x2C; dc(0); xfer(&c, 1); dc(1);
}
static int lcd_open(void) {
    uint8_t mode = SPI_MODE_0;
    spi = open("/dev/spidev0.0", O_RDWR);
    if (spi < 0 || ioctl(spi, SPI_IOC_WR_MODE, &mode) < 0) { perror("/dev/spidev0.0"); return -1; }
    out(0xFF530000, 0xFF530008, 2, 1);                   /* DC */
    out(0xFF530004, 0xFF53000C, 3, 1);                   /* RST released */
    cmd(0x01, 0); usleep(150000);                        /* same settings as the kernel's fb_st7789v */
    cmd(0x11, 0); usleep(120000);
    cmd(0x3A, "53"); cmd(0x36, "00");                    /* 12 bits per pixel, upright */
    cmd(0xB2, "05 05 00 33 33"); cmd(0xB7, "75"); cmd(0xC2, "01 FF"); cmd(0xC3, "13"); cmd(0xC4, "20");
    cmd(0xBB, "22"); cmd(0xC5, "20"); cmd(0xD0, "A4 A1");
    cmd(0xE0, "D0 05 0A 09 08 05 2E 44 45 0F 17 16 2B 33");
    cmd(0xE1, "D0 05 0A 09 08 05 2E 43 45 0F 16 16 2B 33");
    cmd(0x21, 0);
    static const uint8_t black[4096];
    window(0, 319);
    for (int i = 0; i < 320 * RB; i += 4096) xfer(black, 4096);
    cmd(0x29, 0);
    out(0xFF380000, 0xFF380008, 4, 1);                   /* backlight */
    return quit & 4 ? -1 : 0;
}
static uint8_t tx[H][RB];
static int tx_lo, tx_hi, tx_busy;
static pthread_mutex_t mu = PTHREAD_MUTEX_INITIALIZER;
static pthread_cond_t cv = PTHREAD_COND_INITIALIZER;
static int shown_n, skipped_n;
static int64_t tx_ns, tx_worst;
static void *sender(void *x) {
    pthread_mutex_lock(&mu);
    for (;;) {
        while (!tx_busy) pthread_cond_wait(&cv, &mu);
        pthread_mutex_unlock(&mu);
        int64_t t = now();
        window(TOP + tx_lo, TOP + tx_hi);
        xfer(tx[tx_lo], (size_t)(tx_hi - tx_lo + 1) * RB);
        t = now() - t;
        pthread_mutex_lock(&mu);
        tx_ns += t; shown_n++;
        if (t > tx_worst) tx_worst = t;
        tx_busy = 0;
    }
    return 0;
}
static void present(void) {                              /* hand changed rows to the sender if it is free */
    if (!direct || hi < lo) return;
    pthread_mutex_lock(&mu);
    if (!tx_busy) {
        memcpy(tx[lo], cur[lo], (size_t)(hi - lo + 1) * RB);
        tx_lo = lo; tx_hi = hi; lo = H; hi = -1; tx_busy = 1;
        pthread_cond_signal(&cv);
    } else skipped_n++;                                  /* rows stay marked, next frame sends them */
    pthread_mutex_unlock(&mu);
}
static int64_t now(void) {
    struct timespec t;
    clock_gettime(CLOCK_MONOTONIC, &t);
    return t.tv_sec * 1000000000LL + t.tv_nsec;
}
static void on_signal(int s) { quit = 2; }

static void save(const char *path) {
    char tmp[600];
    if (!ram_dirty || !ram_len) return;
    snprintf(tmp, sizeof tmp, "%s.tmp", path);
    FILE *f = fopen(tmp, "wb");
    if (!f) return;
    int ok = fwrite(ram, 1, ram_len, f) == ram_len;
    ok &= !fflush(f) && !fsync(fileno(f));
    ok &= !fclose(f);
    if (ok && !rename(tmp, path)) ram_dirty = 0;
}

int main(int c, char **v) {
    int verbose = 0, sound = 0, limit = 0, a = 1;
    const char *dump = 0;
    for (; a < c && v[a][0] == '-'; a++) {
        if (!strcmp(v[a], "-v")) verbose = 1;
        else if (!strcmp(v[a], "-s")) direct = 1;
        else if (!strcmp(v[a], "-a")) sound = 1;
        else if (!strcmp(v[a], "-p") && a + 1 < c) dump = v[++a];
        else if (!strcmp(v[a], "-t") && a + 1 < c) limit = atoi(v[++a]);
    }
    if (a >= c) { fprintf(stderr, "usage: gbfox [-s] [-a] [-v] [-t seconds] rom.gb ...\n"); return 1; }
    if (direct) {
        for (int i = 0; i < 4; i++) pal[i] = pal[i] >> 12 << 8 | (pal[i] >> 7 & 15) << 4 | (pal[i] >> 1 & 15);
        mask = 0xEEE;
        pthread_t t;
        if (lcd_open() || pthread_create(&t, 0, sender, 0)) return 1;
    } else {
        int f = open("/dev/fb0", O_RDWR);
        struct fb_var_screeninfo vi;
        struct fb_fix_screeninfo fi;
        if (f < 0 || ioctl(f, FBIOGET_VSCREENINFO, &vi) || ioctl(f, FBIOGET_FSCREENINFO, &fi)) { perror("/dev/fb0"); return 1; }
        if (vi.xres < W || vi.yres < W || vi.bits_per_pixel != 16) { fprintf(stderr, "unexpected screen\n"); return 1; }
        stride = fi.line_length;
        fb = mmap(0, fi.smem_len, PROT_READ | PROT_WRITE, MAP_SHARED, f, 0);
        if (fb == MAP_FAILED) { perror("fb mmap"); return 1; }
        memset(fb, 0, stride * vi.yres);
    }
    buttons_init();
    if (sound) {
        FILE *f = fopen(vol_file, "r");
        int x;
        if (f) { if (fscanf(f, "%d", &x) == 1 && x >= 0 && x <= 10) snd_vol = x; fclose(f); }
        if (snd_open()) sound = 0;                       /* games still run without sound */
    }
    signal(SIGINT, on_signal);
    signal(SIGTERM, on_signal);
    int64_t begin = now();

    for (int n = a, fails = 0; !(quit & 2) && fails < c - a; n = n + 1 < c ? n + 1 : a) {
        char sav[512], title[17];
        FILE *r = fopen(v[n], "rb");
        fails++;
        if (!r) { perror(v[n]); continue; }
        fseek(r, 0, SEEK_END); rom_len = ftell(r); rewind(r);
        free(rom);
        rom = rom_len >= 0x150 && rom_len <= 8 << 20 ? malloc(rom_len) : 0;
        int ok = rom && fread(rom, 1, rom_len, r) == rom_len;
        fclose(r);
        if (!ok) { fprintf(stderr, "%s: not a Game Boy file\n", v[n]); continue; }
        snd_live = 0; apu_reset();
        int e = gb_init(&gb, rd, rrd, rwr, err, 0);
        if (e) { fprintf(stderr, "%s: cannot run (code %d)\n", v[n], e); continue; }
        fails = 0;
        memset(ram, 0, sizeof ram);
        if (gb_get_save_size_s(&gb, &ram_len) || ram_len > sizeof ram) ram_len = 0;
        snprintf(sav, sizeof sav, "%s.sav", v[n]);
        if (ram_len && (r = fopen(sav, "rb"))) { if (fread(ram, 1, ram_len, r) != ram_len) fprintf(stderr, "short save file\n"); fclose(r); }
        ram_dirty = 0;
        gb_init_lcd(&gb, line);
        fprintf(stderr, "running %s (%s)\n", v[n], gb_get_rom_name(&gb, title));

        int64_t next = now(), stat = next, busy = 0, worst = 0;
        int frames = 0, late = 0, combo = 0, since_save = 0, vol_wait = 0, vol_save = 0;
        long ahead = SND_AHEAD;
        int shown = 0x7FF;
        snd_live = sound; snd_at = 0; snd_n = 0;
        for (quit = 0; !quit;) {
            int64_t t0 = now();
            int b = buttons(), dv = 0;
            if (verbose && b != shown) fprintf(stderr, "buttons %02x\n", 0x7FF & ~(shown = b));
            combo = !(b & (JOYPAD_START | JOYPAD_SELECT)) ? combo + 1 : !(b & MENU) ? combo + 2 : 0;
            if (combo >= 90) quit = 1;
            if (!(b & VOL_UP)) dv = 1;
            else if (!(b & VOL_DN)) dv = -1;
            else if (!(b & JOYPAD_SELECT) && (b & (JOYPAD_UP | JOYPAD_DOWN)) != (JOYPAD_UP | JOYPAD_DOWN)) {
                dv = b & JOYPAD_UP ? -1 : 1;
                b |= JOYPAD_UP | JOYPAD_DOWN;            /* the game does not see the volume keys */
            }
            if (!dv) vol_wait = 0;
            else if (vol_wait-- <= 0) {                  /* held: one step every 0.2 s */
                int x = snd_vol + dv;
                if (x >= 0 && x <= 10) snd_vol = x, vol_save = 120;
                vol_wait = 12;
            }
            if (vol_save && !--vol_save) { FILE *f = fopen(vol_file, "w"); if (f) { fprintf(f, "%d\n", snd_vol); fclose(f); } }
            gb.direct.joypad = b;
            gb_run_frame(&gb);
            if (sound) ahead = snd_frame();
            present();
            if (++since_save >= 300) since_save = 0, save(sav);
            int64_t t1 = now(), d = t1 - t0;
            busy += d; if (d > worst) worst = d;
            frames++;
            next += FRAME_NS;
            if (sound) {                                 /* follow the sound clock: up to 0.5 % faster or slower */
                long k = (ahead - SND_AHEAD) * 20;
                next += k > 80000 ? 80000 : k < -80000 ? -80000 : k;
            }
            if (next > t1) {
                struct timespec s = {next / 1000000000, next % 1000000000};
                clock_nanosleep(CLOCK_MONOTONIC, TIMER_ABSTIME, &s, 0);
            } else if (t1 - next > 100000000) next = t1, late++;
            if (verbose && t1 - stat > 5000000000LL) {
                fprintf(stderr, "%.1f frames/s, %.2f ms work per frame (worst %.1f), %d resync\n",
                        frames * 1e9 / (t1 - stat), busy / 1e6 / frames, worst / 1e6, late);
                if (sound) fprintf(stderr, "  sound: %.1f ms ready, %d breaks, peak %.2f, volume %d\n", ahead * 1e3 / PCM_RATE, snd_breaks, snd_peak, snd_vol), snd_peak = 0;
                if (direct) {
                    pthread_mutex_lock(&mu);
                    fprintf(stderr, "  screen: %.1f pictures/s, %.2f ms each (worst %.1f), %d had to wait\n",
                            shown_n * 1e9 / (t1 - stat), shown_n ? tx_ns / 1e6 / shown_n : 0, tx_worst / 1e6, skipped_n);
                    shown_n = skipped_n = tx_ns = tx_worst = 0;
                    pthread_mutex_unlock(&mu);
                }
                stat = t1; busy = worst = 0; frames = late = 0;
            }
            if (limit && t1 - begin > limit * 1000000000LL) quit = 2;
        }
        save(sav);
    }
    snd_close();
    if (direct) {                                        /* finish the last picture, then stop */
        for (int i = 0; i < 50 && tx_busy; i++) usleep(2000);
        FILE *d = dump ? fopen(dump, "wb") : 0;
        if (d) { fwrite(cur, 1, sizeof cur, d); fclose(d); }
    }
    return 0;
}
