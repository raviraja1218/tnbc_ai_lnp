#!/usr/bin/env python

"""
Basic QC analysis for a core MD run.

For a given SYSTEM_ID, this script:
- Loads:
    - initial_structure.pdb  (topology)
    - trajectory.dcd         (coordinates)
- Computes:
    - RMSD vs time (relative to first frame)
    - Radius of gyration vs time
- Saves:
    - rmsd.png
    - radius_of_gyration.png
    - summary.json

Assumptions (must match MD script):
- Timestep = 2 fs
- DCDReporter interval = 100 steps
"""

import os
import json
import argparse

import numpy as np
import mdtraj as md
import matplotlib.pyplot as plt


# MD constants (keep consistent with run_md_core_system.py)
DT_FS = 2.0           # femtoseconds per step
REPORT_INTERVAL_STEPS = 100  # DCDReporter frequency


def analyze_system(system_id: str):
    base_run_dir = os.path.join("phase_1_md_simulations", "results", "core_runs", system_id)
    qc_dir = os.path.join("phase_1_md_simulations", "results", "analysis_qc", system_id)
    os.makedirs(qc_dir, exist_ok=True)

    traj_path = os.path.join(base_run_dir, "trajectory.dcd")
    top_path = os.path.join(base_run_dir, "initial_structure.pdb")

    if not os.path.isfile(traj_path):
        raise FileNotFoundError(f"Trajectory not found: {traj_path}")
    if not os.path.isfile(top_path):
        raise FileNotFoundError(f"Topology PDB not found: {top_path}")

    print(f"🔍 Analyzing trajectory for {system_id}")
    print(f"   - Trajectory: {traj_path}")
    print(f"   - Topology:   {top_path}")

    # Load trajectory
    traj = md.load(traj_path, top=top_path)
    n_frames = traj.n_frames

    # Time axis in ps and ns
    dt_ps_per_frame = (DT_FS * REPORT_INTERVAL_STEPS) / 1000.0  # convert fs -> ps
    time_ps = np.arange(n_frames) * dt_ps_per_frame
    time_ns = time_ps / 1000.0

    # RMSD (nm) relative to first frame -> convert to Å
    rmsd_nm = md.rmsd(traj, traj, 0)
    rmsd_A = rmsd_nm * 10.0

    # Radius of gyration (nm) -> Å
    rg_nm = md.compute_rg(traj)
    rg_A = rg_nm * 10.0

    # --- Plot RMSD ---
    rmsd_fig_path = os.path.join(qc_dir, "rmsd.png")
    plt.figure()
    plt.plot(time_ns, rmsd_A)
    plt.xlabel("Time (ns)")
    plt.ylabel("RMSD (Å)")
    plt.title(f"RMSD vs Time – {system_id}")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(rmsd_fig_path, dpi=150)
    plt.close()
    print(f"   💾 Saved RMSD plot: {rmsd_fig_path}")

    # --- Plot Radius of Gyration ---
    rg_fig_path = os.path.join(qc_dir, "radius_of_gyration.png")
    plt.figure()
    plt.plot(time_ns, rg_A)
    plt.xlabel("Time (ns)")
    plt.ylabel("Radius of gyration (Å)")
    plt.title(f"R_g vs Time – {system_id}")
    plt.grid(True, alpha=0.3)
    plt.tight_layout()
    plt.savefig(rg_fig_path, dpi=150)
    plt.close()
    print(f"   💾 Saved R_g plot: {rg_fig_path}")

    # --- Summary JSON ---
    summary = {
        "system_id": system_id,
        "n_frames": int(n_frames),
        "total_time_ns": float(time_ns[-1]) if n_frames > 0 else 0.0,
        "rmsd_A": {
            "mean": float(np.mean(rmsd_A)),
            "std": float(np.std(rmsd_A)),
            "min": float(np.min(rmsd_A)),
            "max": float(np.max(rmsd_A)),
        },
        "rg_A": {
            "mean": float(np.mean(rg_A)),
            "std": float(np.std(rg_A)),
            "min": float(np.min(rg_A)),
            "max": float(np.max(rg_A)),
        },
    }

    summary_path = os.path.join(qc_dir, "summary.json")
    with open(summary_path, "w") as f:
        json.dump(summary, f, indent=2)
    print(f"   💾 Saved summary: {summary_path}")

    print("✅ Analysis complete.")


def main():
    parser = argparse.ArgumentParser(description="Basic QC analysis of a core MD trajectory.")
    parser.add_argument("--system-id", type=str, required=True, help="System ID (e.g., SYSTEM_001)")
    args = parser.parse_args()

    analyze_system(args.system_id)


if __name__ == "__main__":
    main()
