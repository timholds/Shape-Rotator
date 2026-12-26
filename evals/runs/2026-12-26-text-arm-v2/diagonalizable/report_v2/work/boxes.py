# Plain numpy: do the new label boxes (v1, v2 with background boxes, D in the DR corner)
# cover any non-grid stroke (arrows, parallelogram) while A or A^-1 plays?
# Box sizes are generous estimates (Tex at font 36 ~ 0.05 units per TeX pt).
import numpy as np
FW = 8 * 854 / 480 / 2
A = np.array([[1.0, 1.0], [0.5, 1.5]])
V1, V2 = np.array([1.0, 1.0]), np.array([2.0, -1.0])
LW, LH = 0.47 + 0.10, 0.32 + 0.10          # v_i text + 2*0.05 background buff
DW, DH = 5.0 + 0.2, 1.3 + 0.2               # D text + 2*0.1 background buff
dbox = (FW - 0.3 + 0.1 - DW, FW - 0.3 + 0.1, -4 + 0.3 - 0.1, -4 + 0.3 - 0.1 + DH)

def seg_hits_box(p, q, box, n=400):
    x0, x1, y0, y1 = box
    s = np.linspace(0, 1, n)[:, None]
    pts = p + s * (q - p)
    inside = (pts[:, 0] > x0) & (pts[:, 0] < x1) & (pts[:, 1] > y0) & (pts[:, 1] < y1)
    return inside.any()

worst = []
for t in np.linspace(0, 1, 101):
    M = (1 - t) * np.eye(2) + t * A
    e1, e2, i, j = M @ V1, M @ V2, M @ [1, 0], M @ [0, 1]
    b1 = (e1[0] - 0.1 - LW, e1[0] - 0.1, e1[1] + 0.1, e1[1] + 0.1 + LH)   # UL of v1 tip
    b2 = (e2[0] + 0.1, e2[0] + 0.1 + LW, e2[1] - 0.1 - LH, e2[1] - 0.1)   # DR of v2 tip
    O = np.zeros(2)
    strokes = {"v1": (O, e1), "v2": (O, e2), "i_hat": (O, i), "j_hat": (O, j),
               "para e1": (e1, e1 + e2), "para e2": (e2, e1 + e2)}
    for bn, box in [("v1_label", b1), ("v2_label", b2), ("D", dbox)]:
        for sn, (p, q) in strokes.items():
            if seg_hits_box(np.array(p, float), np.array(q, float), box):
                worst.append((round(t, 2), bn, sn))
    # text boxes overlapping each other
    def ov(a, b):
        return a[0] < b[1] and b[0] < a[1] and a[2] < b[3] and b[2] < a[3]
    if ov(b1, dbox) or ov(b2, dbox) or ov(b1, b2):
        worst.append((round(t, 2), "label boxes overlap", ""))
print("D box:", np.round(dbox, 2))
print("conflicts:", worst if worst else "none")
