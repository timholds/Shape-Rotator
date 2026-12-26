import itertools, sys
import numpy as np
sys.path.insert(0, ".")
from layout_model import run

def score(P):
    ok, rep = run(P, verbose=False)
    # worst normalized slack
    return min(v - lim for (o, nm, v, lim) in rep if "visited" not in nm and "slid" not in nm), ok, rep

K = float(sys.argv[1]) if len(sys.argv) > 1 else 0.70
best = None
for Sx in [-1.7, -1.6, -1.5, -1.4]:
  for Sy in np.arange(-1.25, -0.85, 0.05):
    for a in np.arange(2.2, 3.4, 0.1):
      for b in np.arange(1.7, 2.6, 0.1):
        for phi0 in range(0, 61, 5):
          for pbuff in [0.3, 0.35]:
            P = dict(K=K, S=(Sx, Sy), xbuff=0.2, pbuff=pbuff, prot=-45, c_raw=(-0.17, 0.24), L=3*K,
                     ang_left=2.4, ang_y=-1.3, never_buff=0.2, a=a, b=b, phi0=phi0)
            s, ok, rep = score(P)
            if best is None or s > best[0]:
                best = (s, P)
print(best)
