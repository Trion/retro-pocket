"""Builds button_test.gb, a small Game Boy program of our own: it lights a box for each pressed button."""
from PIL import Image, ImageDraw, ImageFont
font = ImageFont.load_default_imagefont() if hasattr(ImageFont, 'load_default_imagefont') else ImageFont.load_default()


def tile(rows):
    return b''.join(bytes((r, r)) for r in rows)


chars = ' ABCDEFGHIJKLMNOPQRSTUVWXYZ+-0123456789'
tiles = b''
for ch in chars:
    im = Image.new('1', (8, 12)); ImageDraw.Draw(im).text((1, 0), ch, 1, font)
    rows = [sum(128 >> x for x in range(8) if im.getpixel((x, y))) for y in range(12)]
    tiles += tile(rows[2:10])
EMPTY, FULL = len(chars), len(chars) + 1
tiles += tile([0xFF] + [0x81] * 6 + [0xFF]) + tile([0xFF] * 8)
m = bytearray(1024)


def text(x, y, s):
    for i, ch in enumerate(s):
        m[y * 32 + x + i] = chars.index(ch)


text(2, 1, 'LUCKFOX GAMEBOY'); text(4, 2, 'BUTTON TEST')
for i, n in enumerate(['A', 'B', 'SELECT', 'START', 'RIGHT', 'LEFT', 'UP', 'DOWN']):
    text(4, 5 + i, n)
text(1, 15, 'HOLD START+SELECT'); text(3, 16, 'FOR NEXT GAME')
T, M = 0x1000, 0x2000
w = lambda v: bytes((v & 255, v >> 8))
copy = bytes.fromhex('2A12130B78B120F8')
code = bytes.fromhex('F331FEDF' 'F044FE9038FA' 'AFE040')
code += b'\x21' + w(T) + b'\x11' + w(0x8000) + b'\x01' + w(len(tiles)) + copy
code += b'\x21' + w(M) + b'\x11' + w(0x9800) + b'\x01' + w(1024) + copy
code += bytes.fromhex('3EE4E047' 'AFE042E043' '3E91E040')
main = 0x150 + len(code)
code += bytes.fromhex('F044FE9020FA' '3E20E000F000F0002FE60FCB3747' '3E10E000F000F0002FE60FB047')
code += b'\x21' + w(0x9800 + 5 * 32 + 14) + b'\x11\x20\x00\x0E\x08'
code += bytes((0xCB, 0x38, 0x3E, EMPTY, 0x30, 2, 0x3E, FULL, 0x77, 0x19, 0x0D, 0x20, 0xF3))
code += bytes.fromhex('F044FE9028FA') + b'\xC3' + w(main)
rom = bytearray(32768)
rom[0x100:0x104] = b'\x00\xC3\x50\x01'
rom[0x134:0x13F] = b'BUTTON TEST'
rom[0x150:0x150 + len(code)] = code
rom[T:T + len(tiles)] = tiles
rom[M:M + 1024] = m
x = 0
for b in rom[0x134:0x14D]:
    x = (x - b - 1) & 255
rom[0x14D] = x
rom[0x14E:0x150] = ((sum(rom)) & 0xFFFF).to_bytes(2, 'big')
open('button_test.gb', 'wb').write(rom)
# scroll_test.gb: the same picture moving one pixel per frame, the hardest case for the screen
k = rom.index(bytes.fromhex('F044FE9028FA') + b'\xC3', 0x150) + 6
rom[k:k + 9] = bytes.fromhex('F0433CE043') + b'\xC3' + w(main) + b'\x00'
open('scroll_test.gb', 'wb').write(rom)
# sound_test.gb: do re mi fa sol la ti do, half a second each, on voice 2
m[:] = bytes(1024)
text(4, 4, 'SOUND TEST'); text(1, 8, 'DO RE MI FA SOL LA'); text(2, 13, 'SELECT+UP LOUDER'); text(1, 14, 'SELECT+DOWN QUIET')
N = 0x3000
play = bytes.fromhex('3E80E026' '3EFFE025' '3E77E024' '3E80E016' '3EF0E017') + b'\x21' + w(N)
play += bytes.fromhex('2AA728F9' 'E0182AE019' '061E' 'F044FE9020FA' 'F044FE9120FA' '05' '20F1' '18E4')
snd = code[:main - 0x150] + play
rom[0x134:0x13F] = b'SOUND TEST\0'
rom[0x150:0x150 + len(code)] = bytes(len(code)); rom[0x150:0x150 + len(snd)] = snd
rom[M:M + 1024] = m
notes = b''.join(w(0x8000 | round(2048 - 131072 / f)) for f in (523.25, 587.33, 659.26, 698.46, 783.99, 880, 987.77, 1046.5)) + b'\0'
rom[N:N + len(notes)] = notes
x = 0
for b in rom[0x134:0x14D]:
    x = (x - b - 1) & 255
rom[0x14D] = x
open('sound_test.gb', 'wb').write(rom)
print('button_test.gb', len(code), 'bytes of code,', len(tiles) // 16, 'tiles')
