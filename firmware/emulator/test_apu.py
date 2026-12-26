"""Checks apu.h on the PC. usage: test_apu.py apu.dll out_folder"""
import ctypes as C, sys, wave, os
import numpy as np
L = C.CDLL(os.path.abspath(sys.argv[1])); out = sys.argv[2]
FP = C.POINTER(C.c_float)
L.t_render.argtypes = [FP, C.c_double, C.c_int]
R, CLK, bad = 48000, 4194304, 0


def run(sec):
    b = np.zeros(int(sec * R) + 8, np.float32)
    return b[:L.t_render(b.ctypes.data_as(FP), sec * CLK, len(b))].copy()


def w(*p):
    for a, v in p: L.t_write(0xFF00 + a, v)


def peak(x):
    s = abs(np.fft.rfft(x * np.hanning(len(x)))); k = s[5:].argmax() + 5
    d = np.log(s[k - 1:k + 2] + 1e-12); k += .5 * (d[0] - d[2]) / (d[0] - 2 * d[1] + d[2])
    return k * R / len(x)


def check(name, ok, info=''):
    global bad
    bad += not ok; print('ok  ' if ok else 'BAD ', name, info)


def fresh():
    L.t_reset(); w((0x26, 0x80), (0x25, 0xFF), (0x24, 0x77))


rms = lambda x: float(np.sqrt(np.mean(x ** 2)))
for ch, regs, mul in ((1, (0x11, 0x12, 0x13, 0x14), 131072), (2, (0x16, 0x17, 0x18, 0x19), 131072)):
    for f in (1750, 1900):
        fresh(); w((regs[0], 0x80), (regs[1], 0xF0), (regs[2], f & 255), (regs[3], 0x80 | f >> 8))
        p, t = peak(run(.5)), mul / (2048 - f); check(f'voice {ch} pitch', abs(p / t - 1) < .002, f'{p:.1f} Hz, expected {t:.1f}')
fresh(); w((0x1A, 0x80), (0x1C, 0x20), *[(0x30 + i, int((7.5 + 7.5 * np.sin(np.pi * i / 8))) * 17) for i in range(16)], (0x1D, 1899 & 255), (0x1E, 0x80 | 1899 >> 8))
p, t = peak(run(.5)), 65536 / (2048 - 1899); check('wave voice pitch', abs(p / t - 1) < .002, f'{p:.1f} Hz, expected {t:.1f}')
w((0x1C, 0x40)); run(.05); half = rms(run(.2)); w((0x1C, 0x20)); run(.05); full = rms(run(.2))
check('wave half volume', .4 < half / full < .55, f'{half / full:.2f}')
fresh(); w((0x21, 0xF0), (0x22, 0x33), (0x23, 0x80)); x = run(.5); s = abs(np.fft.rfft(x))
check('noise is spread out', s.max() ** 2 / (s ** 2).sum() < .02, f'{s.max() ** 2 / (s ** 2).sum():.4f}')
fresh(); w((0x16, 0x80 | 32), (0x17, 0xF0), (0x18, 0), (0x19, 0xC7)); e = 0                             # length 32/256 s
while L.t_read(0xFF26) & 2 and e < .5: run(.001); e += .001
check('note length', abs(e - .125) < .006, f'{e * 1000:.0f} ms, expected 125')
check('status register', L.t_read(0xFF26) == 0xF0, hex(L.t_read(0xFF26)))
fresh(); w((0x16, 0x80), (0x17, 0xF1), (0x18, 0), (0x19, 0x87)); x = run(.5); early, late = rms(x[2400:3600]), rms(x[-4800:])
check('fade out', late < .01 < early, f'{early:.3f} -> {late:.4f}')
fresh(); w((0x10, 0x11), (0x11, 0x80), (0x12, 0xF0), (0x13, 0), (0x14, 0x84)); x = run(.2); check('rising sweep stops itself', not L.t_read(0xFF26) & 1 and rms(x[-2400:]) < .02)
fresh(); w((0x11, 0x80), (0x12, 0xF0), (0x13, 0), (0x14, 0x87), (0x26, 0)); check('main switch off', L.t_read(0xFF12) == 0 and L.t_read(0xFF26) == 0x70)
fresh()
for a in ((0x11, 0x80), (0x12, 0xF0), (0x13, 0), (0x14, 0x87), (0x16, 0x80), (0x17, 0xF0), (0x18, 0), (0x19, 0x87), (0x1A, 0x80), (0x1C, 0x20), (0x1E, 0x87), (0x21, 0xF0), (0x23, 0x80)): w(a)
x = run(.5); check('all four never overflow', abs(x).max() <= 2, f'peak {abs(x).max():.2f} (limiter needed above 1)')
for g in ('maxpirateeb.gb', 'waternet.gbc'):
    data = open(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'games', g), 'rb').read(); rom = (C.c_uint8 * len(data)).from_buffer_copy(data)
    e = L.t_load(rom, len(data)); b = np.zeros(4096, np.float32); parts = []
    for i in range(60 * 40):                                                          # press Start, then A, now and then
        joy = 0xFF & ~(8 if i % 300 in range(120, 126) else 1 if i % 300 in range(240, 246) else 0)
        parts.append(b[:L.t_frame(b.ctypes.data_as(FP), joy)].copy())
    n = np.array([len(p) for p in parts]); x = np.concatenate(parts); loud = [rms(x[i:i + R]) for i in range(0, len(x) - R, R)]
    check(g + ' makes sound', e == 0 and max(loud) > .02, f'loudest second {max(loud):.3f}, peak {abs(x).max():.2f}, {sum(v > .005 for v in loud)} of {len(loud)} s with sound')
    check(g + ' samples per picture', 803 <= n.min() and n.max() <= 805, f'{n.min()}..{n.max()}')
    with wave.open(os.path.join(out, g.split('.')[0] + '.wav'), 'wb') as f:
        f.setnchannels(1); f.setsampwidth(2); f.setframerate(R); f.writeframes((np.clip(x, -1, 1) * 30000).astype('<i2').tobytes())
print('PROBLEMS:', bad); sys.exit(bad > 0)
