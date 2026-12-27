"""2D field calculation (finite differences) of the impedance of outer-layer tracks over a plane, with ground copper beside them and solder mask. mm, ohm."""
import numpy as np, sys
from scipy.sparse import coo_matrix
from scipy.sparse.linalg import spsolve
G = .01
def solve(h, er, w, s=None, side=.2, t=.035, mask=.02, ermask=3.8, wide=1.6, high=1.1):
    """s: gap of a pair, None for one track; side: gap to the ground copper beside, None for none"""
    n = lambda v: int(round(v / G)); nx, ny, nh, nt = n(2 * wide) + 1, n(h + high) + 1, n(h), max(1, n(t)); x = (np.arange(nx) - n(wide)) * G; Y = np.arange(ny)
    V = np.full((ny, nx), np.nan); V[0] = V[-1] = 0; V[:, 0] = V[:, -1] = 0; rows = slice(nh, nh + nt + 1); e = 1e-9
    if s is None: tr = [(abs(x) <= w / 2 + e, 1)]; out = w / 2
    else: tr = [((x >= s / 2 - e) & (x <= s / 2 + w + e), 1), ((x <= -s / 2 + e) & (x >= -s / 2 - w - e), -1)]; out = s / 2 + w
    if side: V[rows, :] = np.where(abs(x) >= out + side - e, 0, V[rows, :])
    for m, v in tr: V[rows, :] = np.where(m, v, V[rows, :])
    def charge(eps):   # eps per cell; energy gives the capacitance
        idx = np.full(V.shape, -1); free = np.isnan(V); idx[free] = np.arange(free.sum()); A, B, val, rhs = [], [], [], np.zeros(free.sum())
        ex = np.zeros((ny, nx - 1)); ex[1:] += eps / 2; ex[:-1] += eps / 2; ey = np.zeros((ny - 1, nx)); ey[:, 1:] += eps / 2; ey[:, :-1] += eps / 2
        links = [((slice(None), slice(None, -1)), (slice(None), slice(1, None)), ex), ((slice(None, -1), slice(None)), (slice(1, None), slice(None)), ey)]
        for p, q, k in links:
            for a, c in ((p, q), (q, p)):
                ia, ic, vc = idx[a].ravel(), idx[c].ravel(), V[c].ravel(); kk = k.ravel(); f = ia >= 0; A.append(ia[f]); B.append(ia[f]); val.append(kk[f]); g = f & (ic >= 0); A.append(ia[g]); B.append(ic[g]); val.append(-kk[g]); r = f & (ic < 0); np.add.at(rhs, ia[r], kk[r] * vc[r])
        U = V.copy(); U[free] = spsolve(coo_matrix((np.concatenate(val), (np.concatenate(A), np.concatenate(B)))).tocsc(), rhs)
        return sum((k * (U[p] - U[q]) ** 2).sum() for p, q, k in links)
    eps = np.ones((ny - 1, nx - 1)); air = charge(eps); eps[:nh] = er; c = (x[1:] + x[:-1]) / 2; cu = np.isfinite(V[nh + 1, 1:]) & np.isfinite(V[nh + 1, :-1]); k = max(1, n(mask)); eps[nh:nh + nt][:, ~cu] = ermask; eps[nh + nt:nh + nt + k][:, cu] = ermask
    d = charge(eps); e0 = 8.854e-12; q = 1 if s is None else 4   # pair: +1 V and -1 V, so 2 V between the tracks
    return 1 / (2.998e8 * e0 * np.sqrt(air * d) / q)
if __name__ == '__main__':
    print('check, 1 track, no side copper, no mask, h .2 w .38 er 4.4 (text book about 50 ohm):', round(solve(.2, 4.4, .38, side=None, mask=.0001, ermask=1), 1))
    for name, h, er in (('7628', .21, 4.4), ('3313', .10, 4.1)):
        for w, s in ((.2, .15), (.22, .13), (.24, .11), (.16, .19), (.14, .21)): print(name, f'USB pair {w}/{s}: {solve(h, er, w, s):.0f} ohm')
        print(name, f'card line .12: {solve(h, er, .12):.0f} ohm')
