"""Runs on the Luckfox while gbfox runs: imitates each button by swapping pull-up for pull-down."""
import mmap, os, struct, time
fd = os.open('/dev/mem', os.O_RDWR | os.O_SYNC); M = {}
def w(a, v):
    p = a & ~0xFFF
    if p not in M: M[p] = mmap.mmap(fd, 4096, offset=p)
    M[p][a & 0xFFF:(a & 0xFFF) + 4] = struct.pack('<I', v)
for n, a, s in (('UP', 0xFF5381C8, 14), ('DOWN', 0xFF568070, 12), ('LEFT', 0xFF568074, 2), ('RIGHT', 0xFF568070, 6),
                ('A', 0xFF5381CC, 2), ('B', 0xFF568074, 0), ('SELECT', 0xFF568070, 4), ('START', 0xFF568070, 8)):
    print('press', n, flush=True)
    w(a, 3 << (s + 16) | 2 << s); time.sleep(.25); w(a, 3 << (s + 16) | 1 << s); time.sleep(.25)
# DOWN and SELECT have a pull-up on the board itself, so they are pulled low by the pin, like a real button
for n, b in (('DOWN', 6), ('SELECT', 2)):
    print('press', n, flush=True)
    w(0xFF560000, 1 << (b + 16)); w(0xFF560008, 1 << (b + 16) | 1 << b); time.sleep(.25)
    w(0xFF560008, 1 << (b + 16)); time.sleep(.25)
