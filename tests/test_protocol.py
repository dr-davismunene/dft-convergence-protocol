import json

import numpy as np
import pytest

from convproto import choose_converged, kmesh_from_spacing, render_inputs, slurm_array_script, write_report


def energy(ecut, e_inf=-1520.3, a=0.8, tau=9.0):
    return e_inf + a * np.exp(-ecut / tau)


def test_choice_matches_analytic_threshold():
    ecut = np.arange(30, 101, 5.0)
    e = energy(ecut)
    tol = 1e-3
    out = choose_converged(ecut, e, tol)
    dev = 0.8 * (np.exp(-ecut / 9) - np.exp(-100 / 9))
    expected = ecut[np.argmax(dev < tol)]
    assert out["value"] == expected and out["sweep_converged"]


def test_accidental_crossing_is_not_accepted():
    values = [10, 20, 30, 40, 50, 60]
    results = [0.30, 0.0001, 0.05, 0.004, 0.0005, 0.0]  # point at 20 crosses the band by accident
    assert choose_converged(values, results, tol=1e-3)["value"] == 50


def test_unconverged_sweep_is_flagged():
    ecut = np.arange(20, 41, 5.0)
    out = choose_converged(ecut, energy(ecut, tau=20), tol=1e-3)
    assert not out["sweep_converged"]


def test_input_validation():
    with pytest.raises(ValueError):
        choose_converged([1, 2], [0, 0], 1e-3)
    with pytest.raises(ValueError):
        choose_converged([3, 2, 1], [0, 0, 0], 1e-3)


def test_kmesh_cubic_and_hexagonal():
    assert kmesh_from_spacing(np.eye(3) * 6.2, spacing=0.2) == (6, 6, 6)  # 2*pi/6.2/0.2 = 5.07 -> 6
    a, c = 3.0, 5.0
    hexcell = [[a, 0, 0], [-a / 2, a * np.sqrt(3) / 2, 0], [0, 0, c]]
    n1, n2, n3 = kmesh_from_spacing(hexcell, spacing=0.25)
    assert n1 == n2 and n3 < n1  # longer c axis needs fewer k-points
    with pytest.raises(ValueError):
        kmesh_from_spacing(np.eye(3), 0)


def test_render_inputs_and_missing_placeholder(tmp_path):
    tpl = "ecutwfc = $ecutwfc\nK_POINTS automatic\n  $kmesh 0 0 0\n"
    paths = render_inputs(tpl, "kmesh", [(4, 4, 4), (6, 6, 6)], tmp_path, fixed={"ecutwfc": 60})
    assert len(paths) == 2 and "6 6 6 0 0 0" in paths[1].read_text()
    with pytest.raises(KeyError):
        render_inputs(tpl, "ecutwfc", [40], tmp_path)


def test_slurm_array_and_report(tmp_path):
    script = slurm_array_script(7)
    assert "#SBATCH --array=0-6" in script and "srun pw.x" in script
    ecut = np.arange(30, 101, 10.0)
    choice = choose_converged(ecut, energy(ecut), 1e-3)
    data = write_report(tmp_path / "r.json", "ecutwfc", ecut, energy(ecut), choice, 1e-3, "Ry; eV/atom")
    assert json.loads((tmp_path / "r.json").read_text())["chosen"] == data["chosen"]


def test_bundled_template_has_expected_placeholders():
    from pathlib import Path
    text = (Path(__file__).resolve().parents[1] / "templates" / "pw_scf.in").read_text()
    for key in ("$ecutwfc", "$ecutrho", "$kmesh", "$nat"):
        assert key in text
