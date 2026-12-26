import sys
sys.path.insert(0, ".")
from layout_model import run
K = 0.68
P = dict(K=K, S=(-1.2, -0.84), xbuff=0.2, pbuff=0.34, prot=-45, c_raw=(-0.17, 0.24), L=3 * K,
         ang_left=2.4, ang_y=-1.0, never_buff=0.2, a=3.2, b=1.8, phi0=48, cap_buff=0.4)
ok, rep = run(P, verbose=1)
print("ALL OK" if ok else "has failures")
print("tightest:")
for o, nm, v, lim in sorted(rep, key=lambda r: r[2] - r[3])[:12]:
    print(f"  {nm}: {v:.3f} (>= {lim})")
