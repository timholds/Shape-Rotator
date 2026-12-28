"""EVAL TOOLING: reference values for grading prompts.yaml, computed rather than remembered.

    python evals/runs/2026-12-28-harder-prompts/reference.py      # prints the values quoted in prompts.yaml

The scene authors choose their own matrices, networks, rates, functions and graphs, so each prompt's check is a
function the grader calls with the scene's own constants. The values printed here are examples, quoted in the
rubric's reference field.
"""

from __future__ import annotations

import numpy as np
from scipy.integrate import solve_ivp
from scipy.special import ellipk


def svd(a) -> dict:
    """Singular values, right and left singular vectors (columns), and |det A|, for a 2x2 matrix."""
    u, s, vt = np.linalg.svd(np.asarray(a, dtype=float))
    return {"sigma": s, "U": u, "V": vt.T, "abs_det": abs(np.linalg.det(a)),
            "check_Av_eq_sigma_u": np.allclose(np.asarray(a, dtype=float) @ vt.T, u * s)}


def pendulum_ratio(amplitude_deg: float) -> float:
    """T / T0 for a pendulum released from rest at this amplitude: (2/pi) K(k), k = sin(amplitude / 2).
    scipy's ellipk takes the parameter m = k**2."""
    k = np.sin(np.radians(amplitude_deg) / 2)
    return 2 / np.pi * ellipk(k * k)


def pendulum_ratio_by_integration(amplitude_deg: float) -> float:
    """The same ratio from integrating theta'' = -sin(theta) (g/L = 1, so T0 = 2 pi) to the first return to rest.
    A cross-check on pendulum_ratio; also what a scene that simulates the motion should reproduce."""
    th0 = np.radians(amplitude_deg)
    hit = lambda t, y: y[1] if t > 1e-6 else 1.0  # noqa: E731  angular velocity zero again: half a period
    hit.terminal, hit.direction = True, 1
    sol = solve_ivp(lambda t, y: [y[1], -np.sin(y[0])], (0, 200), [th0, 0.0], events=hit, rtol=1e-11, atol=1e-12)
    return 2 * sol.t_events[0][0] / (2 * np.pi)


def apparent_rotation(rev_per_s: float, spokes: int, fps: float) -> dict:
    """What a camera shows a wheel with `spokes` identical spokes turning at rev_per_s. The spoke pattern repeats at
    f = spokes * rev_per_s; sampled at fps it aliases to f - fps * round(f / fps), within (-fps/2, fps/2]."""
    f = spokes * rev_per_s
    alias = f - fps * np.round(f / fps)
    return {"pattern_hz": f, "alias_hz": alias, "apparent_rev_per_s": alias / spokes,
            "nyquist_ok": f < fps / 2}


def pagerank(links: dict[str, list[str]], damping: float | None = 0.85, steps: int = 200) -> dict[str, float]:
    """Power iteration from a uniform start. links maps each page to the pages it links to. A page with no out-links
    spreads its rank over every page. damping None means no damping (the plain flow of rank)."""
    pages = sorted(set(links) | {q for qs in links.values() for q in qs})
    n, idx = len(pages), {p: i for i, p in enumerate(pages)}
    m = np.zeros((n, n))
    for p in pages:
        out = links.get(p, [])
        for q in out or pages:
            m[idx[q], idx[p]] += 1 / len(out or pages)
    r = np.full(n, 1 / n)
    for _ in range(steps):
        r = m @ r if damping is None else damping * (m @ r) + (1 - damping) / n
    return dict(zip(pages, r, strict=True))


def main() -> None:
    np.set_printoptions(precision=4, suppress=True)
    a = [[2, 1], [0, 1]]
    s = svd(a)
    print(f"svd {a}: sigma = {s['sigma']}, |det| = {s['abs_det']:.4f} = sigma1*sigma2 = {np.prod(s['sigma']):.4f}, "
          f"A v = sigma u: {s['check_Av_eq_sigma_u']}")
    for deg in (10, 23, 30, 60, 90, 120, 150, 170):
        print(f"pendulum {deg:3d} deg: T/T0 = {pendulum_ratio(deg):.4f} (integrated {pendulum_ratio_by_integration(deg):.4f})")
    for rps, spokes, fps in ((4.6, 5, 24), (4.8, 5, 24), (1.0, 5, 24), (23.0, 1, 24), (25.0, 1, 24)):
        r = apparent_rotation(rps, spokes, fps)
        print(f"wheel {rps} rev/s, {spokes} spokes, {fps} fps: pattern {r['pattern_hz']:.1f} Hz -> "
              f"{r['alias_hz']:+.1f} Hz, appears {r['apparent_rev_per_s']:+.2f} rev/s, Nyquist ok {r['nyquist_ok']}")
    web = {"A": ["B", "C"], "B": ["C"], "C": ["A"], "D": ["C"]}
    for d in (0.85, None):
        print(f"pagerank {web}, damping {d}: " + ", ".join(f"{p} {v:.4f}" for p, v in pagerank(web, d).items()))


if __name__ == "__main__":
    main()
