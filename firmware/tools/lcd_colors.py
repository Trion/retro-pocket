"""Fill the whole screen with red, green, blue, white, then the test picture, again and again."""
import runpy, struct, time
while True:
    for c in (0xF800, 0x07E0, 0x001F, 0xFFFF):
        with open('/dev/fb0', 'r+b', buffering=0) as f:
            f.write(struct.pack('<H', c) * (240 * 320))
        time.sleep(1.5)
    runpy.run_path('/root/retro/lcd_test.py')
    time.sleep(4)
