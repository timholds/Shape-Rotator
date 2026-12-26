# Plain numpy: how far must the grids reach so that every in-between matrix
# (1-t)I + tM of the ApplyMatrix animations still covers the frame?
import numpy as np
FW, FH = 8 * 854 / 480 / 2, 4.0
corners = np.array([[sx * FW, sy * FH] for sx in (-1, 1) for sy in (-1, 1)])
A = np.array([[1.0, 1.0], [0.5, 1.5]])
S = np.array([[1.0, 1.0], [0.0, 1.0]])
R = np.array([[0.0, -1.0], [1.0, 0.0]])
ts = np.linspace(0, 1, 2001)
for name, M in [("A", A), ("S", S), ("R", R)]:
    mx = my = 0
    for t in ts:
        Mt = (1 - t) * np.eye(2) + t * M
        pre = corners @ np.linalg.inv(Mt).T
        mx = max(mx, np.abs(pre[:, 0]).max()); my = max(my, np.abs(pre[:, 1]).max())
    print(f"plane needs |x|>={mx:.2f} |y|>={my:.2f} for {name}")
# eigen-grid: coords a (along V1) and b (along V2); A_t = diag(1+t, 1-t/2) there
V = np.array([[1.0, 2.0], [1.0, -1.0]])  # columns V1, V2
ab = corners @ np.linalg.inv(V).T
print("frame corners in (a,b):", np.round(ab, 2))
amax, bmax = np.abs(ab[:, 0]).max(), np.abs(ab[:, 1]).max()
# A-state is the worst case (t=1): a scaled by 2, b by 1/2
print(f"eig grid needs a-reach >= {amax/2:.2f} (t=1) / {amax:.2f} (t=0), b-reach >= {bmax/0.5:.2f} (t=1)")
