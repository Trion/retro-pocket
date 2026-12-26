/* test helper: the sound chip and the emulator core as a PC library for test_apu.py */
#include "apu.h"
#include <stdlib.h>
#define X __declspec(dllexport)
static float *buf; static int n_buf;
static uint8_t *rom; static size_t rom_len; static uint8_t ram[131072];
static double at;
static void upto(double pos);
static uint8_t audio_read(uint16_t a);
static void audio_write(uint16_t a, uint8_t v);
#define ENABLE_SOUND 1
#define ENABLE_LCD 1
#define PEANUT_GB_12_COLOUR 0
#include "peanut_gb.h"
#include "apu_time.h"
static struct gb_s gb;
static void upto(double pos) { if (buf && pos > at) { n_buf += apu_render(buf + n_buf, pos - at, 1 << 20); at = pos; } }
static uint8_t audio_read(uint16_t a) { upto(apu_time(&gb)); return apu_read(a); }
static void audio_write(uint16_t a, uint8_t v) { upto(apu_time(&gb)); apu_write(a, v); }
static uint8_t rd(struct gb_s *g, const uint_fast32_t a) { return a < rom_len ? rom[a] : 0xFF; }
static uint8_t rrd(struct gb_s *g, const uint_fast32_t a) { return a < sizeof ram ? ram[a] : 0xFF; }
static void rwr(struct gb_s *g, const uint_fast32_t a, const uint8_t v) { if (a < sizeof ram) ram[a] = v; }
static void err(struct gb_s *g, const enum gb_error_e e, const uint16_t a) {}
static void line(struct gb_s *g, const uint8_t *p, const uint_fast8_t y) {}
X void t_reset(void) { apu_reset(); }
X void t_write(int a, int v) { apu_write(a, v); }
X int t_read(int a) { return apu_read(a); }
X int t_render(float *o, double cyc, int max) { return apu_render(o, cyc, max); }
X int t_load(uint8_t *r, int n) { rom = r; rom_len = n; apu_reset(); int e = gb_init(&gb, rd, rrd, rwr, err, 0); if (!e) gb_init_lcd(&gb, line); return e; }
X int t_frame(float *o, int joy) { buf = o; n_buf = 0; at = 0; gb.direct.joypad = joy; gb_run_frame(&gb); upto(LCD_FRAME_CYCLES); return n_buf; }
