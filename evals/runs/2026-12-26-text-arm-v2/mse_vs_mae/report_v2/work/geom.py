# Hand-model of the revised perpendicular() layout (no manim): u = 1, origin from to_edge buffs.
import numpy as np
FX, FY = 854 / 480 * 8 / 2, 4.0
u = 1.0
left = -FX + 0.45; bottom = -FY + 1.2
O = np.array([left + 0.5 * u, bottom + 0.5 * u])
c2p = lambda x, y: O + u * np.array([x, y])
yp = c2p(3, 1)
print("origin", O, "y_pt", yp, "x-axis end", c2p(5.5, 0), "y-axis top", c2p(0, 4.5))
# x label (hat y_1): bottom-left at x-axis UR corner (+0.1 tick) + 0.1*UR; ~0.27 x 0.28
end = c2p(5.5, 0); bl = end + np.array([0.1, 0.1 + 0.1]); box = (bl[0], bl[1], bl[0] + 0.27, bl[1] + 0.28)
print("x label box", box)
xs = np.linspace(box[0], box[2], 30); ys = np.linspace(box[1], box[3], 30)
P = np.array([[x, y] for x in xs for y in ys]) - yp
d1 = np.abs(P).sum(1) / u; d2 = np.hypot(*P.T) / u; dinf = np.abs(P).max(1) / u
for nm, d, R in (("L1", d1, 2.5), ("L2", d2, np.sqrt(5)), ("Linf", dinf, 5 / 3)):
    print(nm, "label min/max dist", d.min().round(3), d.max().round(3), "radius", round(R, 3),
          "crosses" if d.min() < R < d.max() else "clear")
print("lowest ball point", yp[1] - 2.5 * u, "rightmost", yp[0] + 2.5 * u)
