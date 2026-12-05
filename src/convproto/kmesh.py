"""Monkhorst-Pack meshes from a target k-point spacing."""
from __future__ import annotations

import numpy as np


def reciprocal_lattice(cell):
    """Rows are reciprocal vectors b_i (1/A), including the 2*pi factor."""
    return 2 * np.pi * np.linalg.inv(np.asarray(cell, float)).T


def kmesh_from_spacing(cell, spacing):
    """Mesh (n1, n2, n3) with n_i = ceil(|b_i| / spacing); spacing in 1/A (2*pi included)."""
    if spacing <= 0:
        raise ValueError("spacing must be positive")
    lengths = np.linalg.norm(reciprocal_lattice(cell), axis=1)
    return tuple(int(max(1, np.ceil(b / spacing - 1e-9))) for b in lengths)
