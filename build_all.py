"""Regenerate the Matplotlib-based talk assets from checked-in scripts."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path


ROOT = Path(__file__).resolve().parent
SCRIPTS = ROOT / "scripts"


def run(script: str) -> None:
    env = os.environ.copy()
    env["PYTHONPATH"] = str(SCRIPTS)
    env.setdefault("MPLCONFIGDIR", str(ROOT / "_build" / "matplotlib"))
    subprocess.run([sys.executable, str(SCRIPTS / script)], check=True, env=env)


def main() -> None:
    run("make_static_assets.py")
    run("make_a1_orbit.py")
    run("make_a2_asymmetry.py")
    run("make_a3_orbit_coherence.py")
    run("make_a4_symmetry_breaking.py")
    run("make_e1_rjmcmc_birth_death.py")
    run("make_b4_aet_validity.py")
    run("qa_assets.py")


if __name__ == "__main__":
    main()
