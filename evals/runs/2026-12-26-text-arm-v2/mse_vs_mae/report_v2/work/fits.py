import numpy as np
from scipy.optimize import linprog
SQFT = np.array([0.8, 1.2, 1.5, 1.9, 2.3, 2.6])
PRICE = np.array([1.9, 2.6, 2.9, 3.6, 4.1, 6.2])
def fit(norm):
    X = np.column_stack([SQFT, np.ones_like(SQFT)])
    if norm == 2:
        return np.linalg.lstsq(X, PRICE, rcond=None)[0]
    n = len(SQFT)
    if norm == 1:
        c = np.concatenate([[0, 0], np.ones(n)])
        A = np.block([[-X, -np.eye(n)], [X, -np.eye(n)]])
    else:
        c = np.array([0, 0, 1.0])
        A = np.block([[-X, -np.ones((n, 1))], [X, -np.ones((n, 1))]])
    b = np.concatenate([-PRICE, PRICE])
    bounds = [(None, None), (None, None)] + [(0, None)] * (len(c) - 2)
    return linprog(c, A_ub=A, b_ub=b, bounds=bounds).x[:2]
for nm in (1, 2, np.inf):
    m, c = fit(nm)
    print(nm, m, c, "y(0.5)=", m*0.5+c, "y(2.9)=", m*2.9+c)
m, c = fit(2)
r = PRICE - (m*SQFT + c)
print("r", r, "vec:", ",\\ ".join(f"{v:+.2f}" for v in r))
a = np.abs(r); print("sum|r|", a.sum(), "max", a.max(), "argmax", a.argmax())
for p in (1, 2, 30):
    print(p, a**p/np.sum(a**p))
