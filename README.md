# DFT Convergence Protocol

[![tests](https://github.com/dr-davismunene/dft-convergence-protocol/actions/workflows/tests.yml/badge.svg)](https://github.com/dr-davismunene/dft-convergence-protocol/actions/workflows/tests.yml)
[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.24863362.svg)](https://doi.org/10.5281/zenodo.24863362)
![Python](https://img.shields.io/badge/python-3.10%20%7C%203.11%20%7C%203.12-blue)
![License: MIT](https://img.shields.io/badge/license-MIT-green)
![Lint: ruff](https://img.shields.io/badge/lint-ruff-informational)

A small, tested protocol for choosing plane-wave DFT settings (cut-off energy, k-point mesh, or any other numerical parameter) so that each reported value carries a stated tolerance, with the sweep generated from a template, run as a SLURM job array and recorded in a JSON report.

**Origin.** This is an open reference implementation of the convergence protocol I followed in my doctoral research at the University of Nairobi (2021–2025), where I documented convergence tests for k-points, cut-off, supercell size and timestep so that every reported value carried an error budget. It was written in 2026 and is tested on synthetic convergence curves; it contains no thesis data.

![Cut-off and k-mesh convergence with chosen settings](docs/convergence_demo.png)

## What it does

- `choose_converged`: the smallest setting whose result, *and every result above it*, stays within the tolerance of the most accurate calculation. It also flags sweeps that have not converged at their top end.
- `kmesh_from_spacing`: Monkhorst–Pack mesh from a target k-spacing, for any cell shape.
- `render_inputs`: one input per sweep value from a template, failing loudly on any unfilled placeholder.
- `slurm_array_script`: a job-array script that runs every generated input.
- `write_report`: a JSON record of the sweep, tolerance and choice, to keep with the results.
- `templates/pw_scf.in`: a Quantum ESPRESSO template with the placeholders the sweep fills.

## What the tests check

| Test | Expectation |
|---|---|
| Analytic threshold | Chosen cut-off matches the exact answer for an exponential convergence curve |
| Accidental crossings | A single point that happens to fall inside the band is not accepted |
| Unconverged sweeps | Flagged when the last two points still differ by more than the tolerance |
| k-meshes | Correct cubic mesh; a long hexagonal c axis gets fewer points |
| Inputs and jobs | Templates render, unfilled placeholders raise, array range matches the input count |
| Report | JSON record round-trips the chosen value |

## Installation

```bash
git clone https://github.com/dr-davismunene/dft-convergence-protocol.git
cd dft-convergence-protocol
pip install -e ".[dev]"      # package plus test and plotting tools
```

## Run it

```bash
pytest -q                     # run the test suite
ruff check .                  # lint
python examples/demo.py       # regenerate the figure in docs/
```

## Example

```python
import numpy as np
from convproto import choose_converged

ecut = np.arange(30, 111, 10)
energies_per_atom = [...]          # from your sweep, in eV/atom
choice = choose_converged(ecut, energies_per_atom, tol=1e-3)
print(choice["value"], choice["sweep_converged"])
```

## Project structure

```
dft-convergence-protocol/
├── src/convproto/converge.py   choice of converged setting
├── src/convproto/kmesh.py      k-mesh from spacing
├── src/convproto/sweep.py      inputs, SLURM job array, JSON report
├── templates/pw_scf.in         Quantum ESPRESSO input template
├── tests/                      analytic and edge-case tests
├── examples/demo.py            regenerates docs/convergence_demo.png
└── .github/workflows/          lint and tests on every push
```

## Scope and limitations

- Uses the largest setting in the sweep as the reference; if that is not itself converged, the choice is only relative. The `sweep_converged` flag reports this.
- Converges one quantity at a time; energy differences, forces and stresses can converge at different rates and should each be checked.
- Parameters are treated independently; strongly coupled parameters (for example smearing and k-mesh in metals) need a joint scan.
- The SLURM script assumes a module system; adapt the module lines to your cluster.

## Citation

If this code helps your work, please cite it using the metadata in [`CITATION.cff`](CITATION.cff), or use GitHub's **Cite this repository** button.

## Author

Dr. Davis Munene, PhD Physicist and Computational Researcher
[Portfolio](https://dr-davismunene.github.io) · [LinkedIn](https://www.linkedin.com/in/dr-davis-munene-449544447/)

Licence: MIT
