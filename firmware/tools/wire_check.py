"""Runs on the Luckfox. Each screen pin becomes an input for a moment, first with the chip's weak
pull-down, then pull-up. If the level does not follow, something outside (the screen board) holds it.
All registers are put back afterwards."""
import mmap, os, struct, time
fd = os.open('/dev/mem', os.O_RDWR | os.O_SYNC)
M = {}


def reg(a, v=None):
    p = a & ~0xFFF
    if p not in M:
        M[p] = mmap.mmap(fd, 4096, offset=p)
    o = a & 0xFFF
    if v is None:
        return struct.unpack('<I', M[p][o:o + 4])[0]
    M[p][o:o + 4] = struct.pack('<I', v)


# name, mux reg/shift, dir reg/bit, level reg/bit, pull reg/shift
P = [('BL   pin 17', 0xFF388004, 0, 0xFF380008, 4, 0xFF380070, 4, 0xFF388038, 8),
     ('RST  pin 16', 0xFF538010, 12, 0xFF53000C, 3, 0xFF530070, 19, 0xFF5381C8, 6),
     ('DC   pin 11', 0xFF538000, 8, 0xFF530008, 2, 0xFF530070, 2, 0xFF5381C0, 4),
     ('CS   pin 12', 0xFF538010, 0, 0xFF53000C, 0, 0xFF530070, 16, 0xFF5381C8, 0),
     ('SCL  pin 14', 0xFF538010, 4, 0xFF53000C, 1, 0xFF530070, 17, 0xFF5381C8, 2),
     ('SDA  pin 15', 0xFF538010, 8, 0xFF53000C, 2, 0xFF530070, 18, 0xFF5381C8, 4),
     ('free pin 19', 0xFF538018, 0, 0xFF53000C, 8, 0xFF530070, 24, 0xFF5381CC, 0)]
for n, mx, ms, d, db, l, lb, pu, ps in P:
    old = reg(mx), reg(d), reg(pu)
    reg(d, 1 << (db + 16))
    reg(mx, 7 << (ms + 16))
    r = []
    for pull in (2, 1, 2):
        reg(pu, 3 << (ps + 16) | pull << ps)
        time.sleep(.02)
        r.append(reg(l) >> lb & 1)
    # how long the pin stays high after pull-up ends (more wire/chip load = longer)
    reg(pu, 3 << (ps + 16) | old[2] & 3 << ps)
    reg(mx, 7 << (ms + 16) | old[0] & 7 << ms)
    reg(d, 1 << (db + 16) | old[1] & 1 << db)
    s = {(0, 1, 0): 'follows (no strong holder outside)', (1, 1, 1): 'held HIGH from outside',
         (0, 0, 0): 'held LOW from outside'}.get(tuple(r), 'unclear')
    print(n, r, s)
