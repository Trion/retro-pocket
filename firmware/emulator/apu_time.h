/* Clock cycles since the start of this picture (it starts at line 144), so that every sound command lands at its exact moment. */
static double apu_time(struct gb_s *g) {
    double p = g->hram_io[IO_LCDC] & 0x80 ? (g->hram_io[IO_LY] + 154 - 144) % 154 * 456.0 + g->counter.lcd_count : g->counter.lcd_off_count;
    return p > LCD_FRAME_CYCLES ? LCD_FRAME_CYCLES : p;
}
