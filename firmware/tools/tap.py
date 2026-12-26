"""Runs on the Luckfox: tap.py START A RIGHT ... presses buttons by pulling their pins low for a moment."""
import mmap, os, struct, sys, time
fd = os.open('/dev/mem', os.O_RDWR | os.O_SYNC); M = {}
def w(a, v):
    p = a & ~0xFFF
    if p not in M: M[p] = mmap.mmap(fd, 4096, offset=p)
    M[p][a & 0xFFF:(a & 0xFFF) + 4] = struct.pack('<I', v)
P = {'UP': (0xFF530004, 0xFF53000C, 7), 'A': (0xFF530004, 0xFF53000C, 9)}
P.update({n: (0xFF560000, 0xFF560008, b) for n, b in (('DOWN', 6), ('LEFT', 9), ('RIGHT', 3), ('B', 8), ('SELECT', 2), ('START', 4))})
for n in sys.argv[1:]:
    if n[0].isdigit(): time.sleep(float(n)); continue
    o, d, b = P[n]
    w(o, 1 << (b + 16)); w(d, 1 << (b + 16) | 1 << b); time.sleep(.15); w(d, 1 << (b + 16)); time.sleep(.35)
