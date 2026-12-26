"""Fast search: vectorised path checks only (static beat checked later with layout_model.run)."""
import sys
import numpy as np
sys.path.insert(0, ".")
from layout_model import RAW_VERTS, RAW_X0, project, HW, HH

K = float(sys.argv[1]); Sx = float(sys.argv[2]); Sy = float(sys.argv[3])
cap_buff = float(sys.argv[4]) if len(sys.argv) > 4 else 0.4
S = np.array([Sx, Sy])
verts = [K * np.array(v) + S for v in RAW_VERTS]
X0 = K * np.array(RAW_X0) + S
slide = (-3.61, -HH + cap_buff, 3.61, -HH + cap_buff + 0.296)
st = (-3.16, 2.25, 3.16, 2.95)
V = np.array(verts); E = np.roll(V, -1, 0)

def proj_many(X):
    best = None; bd = np.full(len(X), np.inf)
    for a, b in zip(V, E):
        d = b - a
        t = np.clip(((X - a) @ d) / (d @ d), 0, 1)
        q = a + t[:, None] * d
        dd = np.linalg.norm(X - q, axis=1)
        m = dd < bd
        if best is None: best = q.copy()
        best[m] = q[m]; bd[m] = dd[m]
    return best, bd

def inside_many(X):
    s = []
    for a, b in zip(V, E):
        d = b - a
        s.append(d[0] * (X[:, 1] - a[1]) - d[1] * (X[:, 0] - a[0]))
    s = np.array(s)
    return np.all(s > 0, 0) | np.all(s < 0, 0)

def boxes_beyond(A, D, buff, w, h):
    D = D / np.linalg.norm(D, axis=1)[:, None]
    ext = np.abs(D[:, 0]) * w / 2 + np.abs(D[:, 1]) * h / 2
    C = A + D * (buff + ext)[:, None]
    return np.stack([C[:, 0] - w / 2, C[:, 1] - h / 2, C[:, 0] + w / 2, C[:, 1] + h / 2], 1)

def gap(B, bx):
    dx = np.maximum(np.maximum(bx[0] - B[:, 2], B[:, 0] - bx[2]), 0)
    dy = np.maximum(np.maximum(bx[1] - B[:, 3], B[:, 1] - bx[3]), 0)
    return np.hypot(dx, dy)

def bgap(B1, B2):
    dx = np.maximum(np.maximum(B2[:, 0] - B1[:, 2], B1[:, 0] - B2[:, 2]), 0)
    dy = np.maximum(np.maximum(B2[:, 1] - B1[:, 3], B1[:, 1] - B2[:, 3]), 0)
    return np.hypot(dx, dy)

ts = np.linspace(0, 2 * np.pi, 241)
def evaluate(a, b, phi0, tilt=0.0, pbuff=0.3, prot=-45):
    ph = np.radians(phi0)
    Q = np.stack([a * (np.cos(ph + ts) - np.cos(ph)), b * (np.sin(ph + ts) - np.sin(ph))], 1)
    ct, sn = np.cos(np.radians(tilt)), np.sin(np.radians(tilt))
    Q = np.stack([ct * Q[:, 0] - sn * Q[:, 1], sn * Q[:, 0] + ct * Q[:, 1]], 1)
    X = X0 + Q
    if inside_many(X).any():
        return -9, {}
    Pp, d = proj_many(X)
    N = (X - Pp) / d[:, None]
    r = np.radians(prot)
    U = np.stack([np.cos(r) * N[:, 0] - np.sin(r) * N[:, 1], np.sin(r) * N[:, 0] + np.cos(r) * N[:, 1]], 1)
    XL = boxes_beyond(X, N, 0.2, 0.24, 0.18)
    PL = boxes_beyond(Pp, U, pbuff, 0.21, 0.26)
    XD = np.stack([X[:, 0] - .08, X[:, 1] - .08, X[:, 0] + .08, X[:, 1] + .08], 1)
    m = {}
    m["dist"] = d.min() - 0.5
    for nm, B in [("xl", XL), ("pl", PL), ("xd", XD)]:
        m[nm + " frame"] = min((B[:, 0] + HW).min(), (HW - B[:, 2]).min(), (B[:, 1] + HH).min(), (HH - B[:, 3]).min()) - 0.1
        m[nm + " slide"] = gap(B, slide).min() - 0.12
        m[nm + " st"] = gap(B, st).min() - 0.12
    m["pl-xd"] = bgap(PL, XD).min() - 0.1
    m["pl-xl"] = bgap(PL, XL).min() - 0.1
    return min(m.values()), m

best = None
for tilt in range(-40, 41, 10):
  for a in np.arange(2.0, 3.6, 0.1):
    for b in np.arange(1.5, 2.8, 0.1):
        for phi0 in range(-30, 91, 6):
            s, m = evaluate(a, b, phi0, tilt)
            if best is None or s > best[0]:
                best = (s, a, b, phi0, tilt, m)
s, a, b, phi0, tilt, m = best
print(f"K={K} S={S} cap={cap_buff} best slack {s:.3f} a={a:.2f} b={b:.2f} phi0={phi0} tilt={tilt}")
print({k: round(v, 3) for k, v in m.items()})
