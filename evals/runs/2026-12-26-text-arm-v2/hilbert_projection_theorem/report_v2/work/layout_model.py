"""Scratch geometry model of the scene layout (numpy only, no manim).

Text boxes are estimates from Computer Modern / DejaVu metrics:
Tex/MathTex em = font_size/96 units, Text em ~ font_size*0.0139 units.
"""
import sys
import numpy as np

HW, HH = 854 / 480 * 4, 4.0  # frame half width / height

RAW_VERTS = [(-1.5, -1.5), (1.0, -2.0), (2.2, -0.2), (0.8, 1.6), (-1.8, 0.6)]
RAW_X0 = (3.8, 1.8)


def project(x, verts):
    best, bd = None, np.inf
    for a, b in zip(verts, verts[1:] + verts[:1]):
        d = b - a
        t = np.clip(np.dot(x - a, d) / np.dot(d, d), 0, 1)
        q = a + t * d
        if np.linalg.norm(x - q) < bd:
            best, bd = q, np.linalg.norm(x - q)
    return best


def inside(x, verts):
    s = []
    for a, b in zip(verts, verts[1:] + verts[:1]):
        d = b - a
        s.append(d[0] * (x[1] - a[1]) - d[1] * (x[0] - a[0]))
    return all(v > 0 for v in s) or all(v < 0 for v in s)


def box(cx, cy, w, h):
    return (cx - w / 2, cy - h / 2, cx + w / 2, cy + h / 2)


def box_gap(a, b):
    dx = max(b[0] - a[2], a[0] - b[2], 0)
    dy = max(b[1] - a[3], a[1] - b[3], 0)
    return np.hypot(dx, dy)


def seg_box_dist(p, q, bx, n=200):
    ts = np.linspace(0, 1, n)
    pts = p[None] + ts[:, None] * (q - p)[None]
    dx = np.maximum(np.maximum(bx[0] - pts[:, 0], pts[:, 0] - bx[2]), 0)
    dy = np.maximum(np.maximum(bx[1] - pts[:, 1], pts[:, 1] - bx[3]), 0)
    return float(np.min(np.hypot(dx, dy)))


def circle_box_dist(c, r, bx, n=720):
    th = np.linspace(0, 2 * np.pi, n)
    pts = c[None] + r * np.stack([np.cos(th), np.sin(th)], 1)
    dx = np.maximum(np.maximum(bx[0] - pts[:, 0], pts[:, 0] - bx[2]), 0)
    dy = np.maximum(np.maximum(bx[1] - pts[:, 1], pts[:, 1] - bx[3]), 0)
    return float(np.min(np.hypot(dx, dy)))


def poly_box_dist(verts, bx):
    return min(seg_box_dist(a, b, bx) for a, b in zip(verts, verts[1:] + verts[:1]))


def beyond(anchor, direction, buff, w, h):
    d = direction / np.linalg.norm(direction)
    ext = abs(d[0]) * w / 2 + abs(d[1]) * h / 2
    c = anchor + d * (buff + ext)
    return box(c[0], c[1], w, h)


def rot(v, deg):
    a = np.radians(deg)
    return np.array([np.cos(a) * v[0] - np.sin(a) * v[1], np.sin(a) * v[0] + np.cos(a) * v[1]])


def run(P, verbose=True):
    K, S = P["K"], np.array(P["S"])
    verts = [K * np.array(v) + S for v in RAW_VERTS]
    X0 = K * np.array(RAW_X0) + S
    p = project(X0, verts)
    dist = np.linalg.norm(X0 - p)
    n0 = (X0 - p) / dist

    # text boxes
    title = box(0, 3.7 - 0.55 / 2 - P.get("title_dy", 0), 8.58, 0.55)
    st_top = title[1] - P.get("st_buff", 0.2)
    statement = box(0, st_top - 0.70 / 2, 6.31, 0.70)
    cb = -HH + P.get("cap_buff", 0.4)
    inflate = box(0, cb + 0.231 / 2, 5.99, 0.231)
    once = box(0, inflate[1] + 0.231 / 2 - 0, 6.73, 0.296)
    once = box(0, (inflate[1] + inflate[3]) / 2, 6.73, 0.296)
    cond = box(0, cb + 0.375 / 2, 5.70, 0.375)
    slide = box(0, cb + 0.296 / 2, 7.22, 0.296)

    XW, XH = 0.24, 0.18
    PW, PH = 0.21, 0.26
    CW, CH = 0.33, 0.33
    xbuff, pbuff, prot = P["xbuff"], P["pbuff"], P["prot"]

    def xlab(x, pp):
        return beyond(x, x - pp, xbuff, XW, XH)

    def plab(x, pp):
        return beyond(pp, rot((x - pp) / np.linalg.norm(x - pp), prot), pbuff, PW, PH)

    cpos = K * np.array(P["c_raw"]) + S
    clab = box(cpos[0], cpos[1], CW, CH)
    report = []

    def chk(name, val, lim):
        ok = val >= lim
        report.append((ok, name, val, lim))

    # ---- ball beat
    xl0, pl0 = xlab(X0, p), plab(X0, p)
    for nm, bx in [("title", title), ("statement", statement), ("inflate", inflate), ("once", once),
                   ("xlab", xl0), ("plab", pl0), ("clab", clab)]:
        chk(f"ball vs {nm}", circle_box_dist(X0, dist, bx), 0.1)
    chk("ball in frame top", HH - (X0[1] + dist), 0.1)
    chk("ball in frame right", HW - (X0[0] + dist), 0.1)
    for nm, bx in [("plab", pl0), ("xlab", xl0), ("inflate", inflate), ("once", once), ("statement", statement)]:
        chk(f"polygon vs {nm}", poly_box_dist(verts, bx), 0.1)
    chk("clab inside poly margin", poly_box_dist(verts, clab), 0.12)
    chk("seg vs plab", seg_box_dist(X0, p, pl0), 0.08)
    chk("seg vs xlab", seg_box_dist(X0, p, xl0), 0.08)
    chk("xlab vs statement", box_gap(xl0, statement), 0.15)

    # ---- angle beat
    L = P["L"]
    sd = np.array([-n0[1], n0[0]])
    s1, s2 = p - L * sd, p + L * sd
    ang_w, ang_h = 3.3, 0.333
    ang = box(P["ang_left"] + ang_w / 2, P["ang_y"], ang_w, ang_h)
    never = box(0, cond[3] + P["never_buff"] + 0.217 / 2, 6.49, 0.217)
    A = verts[0]
    for nm, bx in [("statement", statement), ("cond", cond), ("never", never), ("ang", ang), ("plab", pl0),
                   ("xlab", xl0), ("clab", clab)]:
        chk(f"support vs {nm}", seg_box_dist(s1, s2, bx), 0.1)
    for nm, bx in [("ang", ang), ("never", never)]:
        chk(f"polygon vs {nm}", poly_box_dist(verts, bx), 0.15)
        chk(f"seg vs {nm}", seg_box_dist(X0, p, bx), 0.15)
        chk(f"xlab vs {nm}", box_gap(xl0, bx), 0.15)
        chk(f"plab vs {nm}", box_gap(pl0, bx), 0.15)
        chk(f"clab vs {nm}", box_gap(clab, bx), 0.15)
        chk(f"xdot vs {nm}", box_gap(box(X0[0], X0[1], 0.16, 0.16), bx), 0.15)
    chk("ang right in frame", HW - ang[2] - 0.35, 0.0)
    chk("never vs cond", box_gap(never, cond), 0.1)
    chk("ang vs never", box_gap(ang, never), 0.1)
    chk("toc(p->A) vs clab", seg_box_dist(p, A, clab), 0.1)
    chk("toc(p->A) vs plab", seg_box_dist(p, A, pl0), 0.1)
    chk("cdot vs never", box_gap(box(A[0], A[1], 0.16, 0.16), never), 0.15)
    # sweep of c around boundary: angle readout vs to_c line
    bpts = []
    for a, b in zip(verts, verts[1:] + verts[:1]):
        for t in np.linspace(0, 1, 40):
            bpts.append(a + t * (b - a))
    chk("toc sweep vs ang", min(seg_box_dist(p, c, ang, 30) for c in bpts), 0.1)
    chk("toc sweep vs never", min(seg_box_dist(p, c, never, 30) for c in bpts), 0.1)

    # ---- move beat
    a_, b_, ph = P["a"], P["b"], np.radians(P["phi0"])

    def xn(t):
        return X0 + np.array([a_ * (np.cos(ph + t) - np.cos(ph)), b_ * (np.sin(ph + t) - np.sin(ph))])

    ts = np.linspace(0, 2 * np.pi, 721)
    mind, worst = {}, {}
    visits = set()
    edges_hit = set()

    def upd(k, v):
        if v < mind.get(k, np.inf):
            mind[k] = v

    for t in ts:
        x = xn(t)
        if inside(x, verts):
            upd("x outside C", -1)
        pp = project(x, verts)
        d = np.linalg.norm(x - pp)
        upd("|x-p| (move)", d)
        xl, pl = xlab(x, pp), plab(x, pp)
        xd = box(x[0], x[1], 0.16, 0.16)
        for nm, bx in [("xlab", xl), ("plab", pl), ("xdot", xd)]:
            upd(f"{nm} frame L", bx[0] + HW)
            upd(f"{nm} frame R", HW - bx[2])
            upd(f"{nm} frame B", bx[1] + HH)
            upd(f"{nm} frame T", HH - bx[3])
            upd(f"{nm} vs slide", box_gap(bx, slide))
            upd(f"{nm} vs statement", box_gap(bx, statement))
            upd(f"{nm} vs title", box_gap(bx, title))
        upd("plab vs polygon", poly_box_dist(verts, pl))
        upd("xlab vs polygon", poly_box_dist(verts, xl))
        upd("plab vs xlab", box_gap(pl, xl))
        upd("plab vs xdot", box_gap(pl, xd))
        upd("seg vs plab", seg_box_dist(x, pp, pl, 40))
        upd("seg vs xlab", seg_box_dist(x, pp, xl, 40))
        upd("clab vs xlab", box_gap(clab, xl))
        for i, v in enumerate(verts):
            if np.linalg.norm(pp - v) < 1e-9:
                visits.add(i)
        for i, (aa, bb) in enumerate(zip(verts, verts[1:] + verts[:1])):
            dd = bb - aa
            tt = np.dot(pp - aa, dd) / np.dot(dd, dd)
            cr = dd[0] * (pp - aa)[1] - dd[1] * (pp - aa)[0]
            if 1e-6 < tt < 1 - 1e-6 and abs(cr) < 1e-9:
                edges_hit.add(i)
    lims = {"x outside C": 0, "|x-p| (move)": 0.45}
    for k, v in mind.items():
        lim = lims.get(k, 0.1)
        if "frame" in k:
            lim = 0.08
        report.append((v >= lim, "move: " + k, v, lim))
    report.append((len(visits) == 5, "corners visited", len(visits), 5))
    report.append((len(edges_hit) == 5, "edges slid", len(edges_hit), 5))
    xs = np.array([xn(t) for t in ts])
    if verbose:
        print(f"K={K} S={S} X0={X0.round(3)} p={p.round(3)} dist={dist:.3f}")
        print("verts", [tuple(v.round(2)) for v in verts])
        print(f"path x[{xs[:,0].min():.2f},{xs[:,0].max():.2f}] y[{xs[:,1].min():.2f},{xs[:,1].max():.2f}]")
        print(f"support ends {s1.round(2)} {s2.round(2)}  ball y[{X0[1]-dist:.2f},{X0[1]+dist:.2f}] x[{X0[0]-dist:.2f},{X0[0]+dist:.2f}]")
        print("statement", np.round(statement, 2), "never", np.round(never, 2), "ang", np.round(ang, 2))
        for ok, nm, v, lim in report:
            if not ok or verbose > 1:
                print(("  ok  " if ok else "  FAIL"), f"{nm}: {v:.3f} (need >= {lim})")
    return all(r[0] for r in report), report


if __name__ == "__main__":
    P = dict(K=0.70, S=(-1.5, -1.0), xbuff=0.2, pbuff=0.3, prot=-45, c_raw=(-0.17, 0.24), L=2.1,
             ang_left=2.4, ang_y=-1.3, never_buff=0.2, a=2.6, b=2.1, phi0=25)
    ok, _ = run(P, verbose=2)
    print("ALL OK" if ok else "has failures")
