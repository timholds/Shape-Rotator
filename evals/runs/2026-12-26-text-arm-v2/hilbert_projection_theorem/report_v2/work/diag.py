import sys
import numpy as np
sys.argv = ["x", "0.70", "-1.5", "-0.92", "0.3"]
exec(open("search3.py").read().split("\nbest = None")[0])
a, b, phi0, tilt = 3.0, 1.9, 42, 0
ph = np.radians(phi0)
Q = np.stack([a * (np.cos(ph + ts) - np.cos(ph)), b * (np.sin(ph + ts) - np.sin(ph))], 1)
X = X0 + Q
Pp, d = proj_many(X)
for i in range(0, len(ts), 10):
    print(f"t={ts[i]:.2f} x=({X[i,0]:.2f},{X[i,1]:.2f}) p=({Pp[i,0]:.2f},{Pp[i,1]:.2f}) |x-p|={d[i]:.2f}")
print("verts", np.round(V, 2), "X0", X0)
