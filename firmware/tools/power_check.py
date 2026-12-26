"""Runs on the Luckfox. All five signal pins are released together with weak pull-downs, so they cannot
power the screen board. If they stay high, the board really gets power from its VCC pin.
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
Q = P[1:6]
old = [(reg(p[1]), reg(p[3]), reg(p[7])) for p in Q]
for n, mx, ms, d, db, l, lb, pu, ps in Q:
    reg(pu, 3 << (ps + 16) | 2 << ps)
    reg(d, 1 << (db + 16))
    reg(mx, 7 << (ms + 16))
out = []
BL = P[0]
bl_old = reg(0xFF380000), reg(0xFF380008), reg(BL[7])
reg(0xFF380008, 1 << 20 | 1 << 4)
for level in (1, 0, 1, 0, 1, 0):
    reg(0xFF380000, 1 << 20 | level << 4)
    time.sleep(.4)
    out.append(('BL high' if level else 'BL low ', [reg(q[5]) >> q[6] & 1 for q in Q]))
reg(0xFF380008, 1 << 20)          # BL released too, weak pull-down: nothing but VCC can feed the board
reg(BL[7], 3 << 24 | 2 << 8)
time.sleep(1)
out.append(('BL released', [reg(q[5]) >> q[6] & 1 for q in Q]))
reg(BL[7], 3 << 24 | bl_old[2] & 3 << 8)
reg(0xFF380000, 1 << 20 | bl_old[0] & 1 << 4)
reg(0xFF380008, 1 << 20 | bl_old[1] & 1 << 4)
for (n, mx, ms, d, db, l, lb, pu, ps), o in zip(Q, old):
    reg(mx, 7 << (ms + 16) | o[0] & 7 << ms)
    reg(d, 1 << (db + 16) | o[1] & 1 << db)
    reg(pu, 3 << (ps + 16) | o[2] & 3 << ps)
print('RST DC CS SCL SDA')
for o in out:
    print(o)
