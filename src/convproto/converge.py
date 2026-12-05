"""Pick the cheapest setting whose result stays within a tolerance of the most accurate one."""
from __future__ import annotations

import numpy as np


def choose_converged(values, results, tol, reference="last"):
    """Smallest parameter value whose result, and every result above it, lies within ``tol`` of the reference.

    values: increasing parameter values (cut-off in Ry, k-mesh density, smearing...).
    results: the quantity that must converge (energy per atom, pressure, a force, a gap).
    reference: "last" uses the most accurate calculation in the sweep.
    Requiring all later points to stay inside the band avoids accepting an accidental crossing.

    Returns dict with the chosen value, its deviation, the per-point deviations and a flag for whether
    the sweep itself looks converged (the last two points agree within tol).
    """
    v = np.asarray(values, float)
    r = np.asarray(results, float)
    if v.size < 3:
        raise ValueError("need at least three points to judge convergence")
    if np.any(np.diff(v) <= 0):
        raise ValueError("parameter values must be strictly increasing")
    ref = r[-1] if reference == "last" else float(reference)
    dev = np.abs(r - ref)
    inside = dev < tol
    tail_ok = np.logical_and.accumulate(inside[::-1])[::-1]
    idx = int(np.argmax(tail_ok))
    return {"value": float(v[idx]), "index": idx, "deviation": float(dev[idx]), "deviations": dev,
            "sweep_converged": bool(abs(r[-1] - r[-2]) < tol)}
