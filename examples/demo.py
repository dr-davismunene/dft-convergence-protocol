"""Produce docs/convergence_demo.png: cut-off and k-mesh convergence with the chosen settings (synthetic data)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np

from convproto import choose_converged

tol = 1e-3  # eV/atom
rng = np.random.default_rng(0)
ecut = np.arange(30, 111, 5.0)
e_cut = 0.8 * np.exp(-ecut / 9.0) + rng.normal(0, 5e-5, ecut.size)
k = np.arange(2, 15)
e_k = 0.05 * np.cos(2.3 * k) * np.exp(-k / 2.2) + rng.normal(0, 5e-5, k.size)

fig, axes = plt.subplots(1, 2, figsize=(10.5, 4.0))
for ax, x, y, label in ((axes[0], ecut, e_cut, "ecutwfc (Ry)"), (axes[1], k, e_k, "k-mesh n × n × n")):
    c = choose_converged(x, y, tol)
    ax.semilogy(x, np.maximum(c["deviations"], 1e-6), "o-", color="#2f5fb3")
    ax.axhline(tol, color="#d1772e", ls="--", lw=1, label=f"tolerance {tol * 1000:.0f} meV/atom")
    ax.axvline(c["value"], color="k", ls=":", lw=1, label=f"chosen: {c['value']:g}")
    ax.set(xlabel=label, ylabel="|E − E_ref| (eV/atom)")
    ax.legend(fontsize=8)
axes[0].set_title("Plane-wave cut-off")
axes[1].set_title("k-point sampling (oscillating, as in metals)")
fig.suptitle("Synthetic convergence data", fontsize=9, color="#5b6474")
fig.tight_layout()
out = Path(__file__).resolve().parents[1] / "docs" / "convergence_demo.png"
fig.savefig(out, dpi=130)
print("saved", out)
