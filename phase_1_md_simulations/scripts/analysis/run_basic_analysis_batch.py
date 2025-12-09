#!/usr/bin/env python
"""
Run basic RMSD + radius of gyration analysis for a batch of core systems.

It just wraps analyze_trajectory_basic.py for a list of system IDs and
checks that both the trajectory and topology files exist.
"""

import subprocess
import sys
from pathlib import Path

# 🔹 Systems we want to analyze in the core set
SYSTEMS = [
    "SYSTEM_001",
    "SYSTEM_002",
    "SYSTEM_003",
    "SYSTEM_004",
    "SYSTEM_005",
    "SYSTEM_006",
    "SYSTEM_007",
    "SYSTEM_008",
    "SYSTEM_009",
    "SYSTEM_010",
]


def main() -> None:
    # 🧠 IMPORTANT: this file is in:
    #   project_root/phase_1_md_simulations/scripts/analysis/run_basic_analysis_batch.py
    # So:
    #   parents[0] = analysis
    #   parents[1] = scripts
    #   parents[2] = phase_1_md_simulations
    #   parents[3] = project_root  ✅
    project_root = Path(__file__).resolve().parents[3]

    analysis_script = (
        project_root
        / "phase_1_md_simulations"
        / "scripts"
        / "analysis"
        / "analyze_trajectory_basic.py"
    )

    for sid in SYSTEMS:
        out_dir = (
            project_root
            / "phase_1_md_simulations"
            / "results"
            / "core_runs"
            / sid
        )
        traj = out_dir / "trajectory.dcd"
        top = out_dir / "initial_structure.pdb"

        if not traj.exists() or not top.exists():
            print(f"⚠️ Skipping {sid}: missing traj or topology")
            print(f"   - traj exists? {traj.exists()} ({traj})")
            print(f"   - top  exists? {top.exists()} ({top})")
            continue

        print("\n==============================")
        print(f"▶ Analyzing {sid}")
        print("==============================")

        subprocess.run(
            [sys.executable, str(analysis_script), "--system-id", sid],
            check=False,
        )


if __name__ == "__main__":
    main()
