"""Generate sweep inputs from a template, a SLURM job array, and a JSON record of the choice made."""
from __future__ import annotations

import json
from pathlib import Path
from string import Template


def render_inputs(template_text, parameter, values, outdir, fixed=None):
    """Write one input per value, substituting $<parameter> and any fixed placeholders. Returns the file paths."""
    outdir = Path(outdir)
    outdir.mkdir(parents=True, exist_ok=True)
    tpl = Template(template_text)
    paths = []
    for i, value in enumerate(values):
        mapping = dict(fixed or {})
        mapping[parameter] = " ".join(map(str, value)) if isinstance(value, (tuple, list)) else value
        text = tpl.substitute(mapping)  # raises KeyError if a placeholder is left unfilled
        path = outdir / f"{parameter}_{i:02d}.in"
        path.write_text(text)
        paths.append(path)
    return paths


def slurm_array_script(n_jobs, job_name="conv", ntasks=32, time="02:00:00", executable="pw.x",
                       input_glob="*.in", modules=("quantum-espresso",)):
    """A SLURM job-array script that runs each generated input once."""
    if n_jobs < 1:
        raise ValueError("need at least one job")
    mods = "\n".join(f"module load {m}" for m in modules)
    return f"""#!/bin/bash
#SBATCH --job-name={job_name}
#SBATCH --ntasks={ntasks}
#SBATCH --time={time}
#SBATCH --array=0-{n_jobs - 1}
#SBATCH --output=%x_%a.out
set -euo pipefail
{mods}
inputs=($(ls {input_glob} | sort))
inp=${{inputs[$SLURM_ARRAY_TASK_ID]}}
srun {executable} -in "$inp" > "${{inp%.in}}.out"
"""


def write_report(path, parameter, values, results, choice, tol, units):
    """Record the sweep, the tolerance and the choice, so a reported value carries its error budget."""
    data = {"parameter": parameter, "units": units, "tolerance": tol, "values": list(map(float, values)),
            "results": list(map(float, results)), "chosen": choice["value"],
            "deviation_at_choice": choice["deviation"], "sweep_converged": choice["sweep_converged"]}
    Path(path).write_text(json.dumps(data, indent=2))
    return data
