import sys
sys.path.insert(0, ".")
from layout_model import run
K = 0.68
for pbuff in [0.3, 0.32, 0.34]:
  for prot in [-45, -42, -40]:
    for a, b, phi0 in [(3.2, 1.8, 48), (3.3, 1.8, 48), (3.2, 1.85, 50)]:
        P = dict(K=K, S=(-1.2, -0.84), xbuff=0.2, pbuff=pbuff, prot=prot, c_raw=(-0.17, 0.24), L=3 * K,
                 ang_left=2.4, ang_y=-1.0, never_buff=0.2, a=a, b=b, phi0=phi0, cap_buff=0.4)
        ok, rep = run(P, verbose=0)
        worst = sorted(rep, key=lambda r: r[2] - r[3])[:3]
        print(pbuff, prot, (a, b, phi0), ok, [(nm, round(v - lim, 3)) for o, nm, v, lim in worst if "visited" not in nm and "slid" not in nm])
