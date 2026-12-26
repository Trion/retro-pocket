"""Test picture for the 240x240 ST7789 screen on /dev/fb0 (runs on the Luckfox).
Shows red, green and blue bars, a white border, and a yellow square in the top left corner."""
import struct, time
B = '/sys/class/graphics/fb0/'
w, h = map(int, open(B + 'virtual_size').read().split(','))
stride = int(open(B + 'stride').read())
print('framebuffer', w, 'x', h, 'stride', stride, 'bits', open(B + 'bits_per_pixel').read().strip())
S = 240


def rgb(r, g, b):
    return struct.pack('<H', (r >> 3) << 11 | (g >> 2) << 5 | b >> 3)


R, G, BL, W, Y, K = rgb(255, 0, 0), rgb(0, 255, 0), rgb(0, 0, 255), rgb(255, 255, 255), rgb(255, 255, 0), rgb(0, 0, 0)
buf = bytearray(stride * h)
for y in range(min(S, h)):
    if y < 4 or y >= S - 4:
        row = W * S
    else:
        bar = (R, G, BL)[min(y * 3 // S, 2)]
        row = W * 4 + bar * (S - 8) + W * 4
        if 14 <= y < 54:
            row = row[:28] + Y * 40 + row[108:]
    buf[y * stride:y * stride + S * 2] = row
t = time.time()
with open('/dev/fb0', 'r+b', buffering=0) as f:
    f.write(buf)
print('picture sent, %.0f ms' % ((time.time() - t) * 1000))
