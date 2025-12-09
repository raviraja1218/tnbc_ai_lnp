#!/usr/bin/env python

"""
analyze_real_system_basic.py

Basic RMSD + radius-of-gyration analysis for real MD systems
run via scripts/real_md/run_md_real_system.py.

Assumes layout:

  tnbc_ai_lnp/
    phase_1_md_simulations/
      data/
        real_systems/
          SYSTEM_REAL_001/
            initial_structure.pdb
            metadata.json
      results/
        real_runs/
          SYSTEM_REAL_001/
            trajectory.dcd
            log.txt

Outputs:

  phase_1_md_simulations/results/analysis_qc_real/SYSTEM_REAL_001/
    rmsd.png
    radius_of_gyration.png
    summary.json
"""

import argparse
import json
from pathlib import Path
from typing import Dict, Any

import mdtraj as md
import matplotlib.pyplot as plt
import pandas as pd


# -------------------------------------------------------------------------
# Path helpers
# -------------------------------------------------------------------------


def get_project_root() -> Path:
    """
    Return the project root directory (tnbc_ai_lnp).

    We assume this file lives at:
      tnbc_ai_lnp/phase_1_md_simulations/scripts/analysis/analyze_real_system_basic.py
    """
    here = Path(__file__).resolve()
    # .../tnbc_ai_lnp/phase_1_md_simulations/scripts/analysis/analyze_real_system_basic.py
    return here.parents[3]


# -------------------------------------------------------------------------
# Core analysis
# -------------------------------------------------------------------------


def analyze_real_system(system_id: str, report_interval: int = 1000) -> Dict[str, Any]:
    """
    Analyze RMSD and Rg for a real MD system.

    Parameters
    ----------
    system_id : str
        e.g. "SYSTEM_REAL_001"
    report_interval : int
        Number of MD steps between trajectory/log frames. Should match
        the value used in run_md_real_system.py (default 1000).
    """
    project_root = get_project_root()
    phase1_dir = project_root / "phase_1_md_simulations"

    # Paths
    top_path = (
        phase1_dir / "data" / "real_systems" / system_id / "initial_structure.pdb"
    )
    traj_path = phase1_dir / "results" / "real_runs" / system_id / "trajectory.dcd"
    log_path = phase1_dir / "results" / "real_runs" / system_id / "log.txt"

    out_dir = phase1_dir / "results" / "analysis_qc_real" / system_id
    out_dir.mkdir(parents=True, exist_ok=True)

    print("==============================")
    print(f"▶ Analyzing real system: {system_id}")
    print("==============================")
    print(f"   - Topology:   {top_path}")
    print(f"   - Trajectory: {traj_path}")
    print(f"   - Log:        {log_path}")

    if not top_path.is_file():
        raise FileNotFoundError(f"Topology not found: {top_path}")
    if not traj_path.is_file():
        raise FileNotFoundError(f"Trajectory not found: {traj_path}")
    if not log_path.is_file():
        raise FileNotFoundError(f"Log file not found: {log_path}")

    # Load trajectory
    traj = md.load_dcd(str(traj_path), top=str(top_path))
    n_frames = traj.n_frames

    # ------------------------------------------------------------------
    # Estimate total time from the log (StateDataReporter output)
    # ------------------------------------------------------------------
    # The log is tab-separated, time column typically in picoseconds.
    df_log = pd.read_csv(log_path, comment="#", sep="\t")
    if "time" in df_log.columns:
        # time usually in ps; convert to ns
        total_time_ns = float(df_log["time"].iloc[-1]) * 0.001
    else:
        # fallback: treat each frame as arbitrary 0.001 ns
        total_time_ns = n_frames * 0.001

    # ------------------------------------------------------------------
    # RMSD and radius of gyration
    # ------------------------------------------------------------------
    rmsd = md.rmsd(traj, traj, 0)  # vs first frame
    rg = md.compute_rg(traj)  # in nm

    rmsd_mean = float(rmsd.mean())
    rmsd_std = float(rmsd.std())
    rmsd_min = float(rmsd.min())
    rmsd_max = float(rmsd.max())

    rg_mean = float(rg.mean())
    rg_std = float(rg.std())
    rg_min = float(rg.min())
    rg_max = float(rg.max())

    # ------------------------------------------------------------------
    # Plots
    # ------------------------------------------------------------------
    time_axis = df_log["time"].values * 0.001 if "time" in df_log.columns else range(
        n_frames
    )

    # RMSD plot
    plt.figure()
    plt.plot(time_axis, rmsd)
    plt.xlabel("Time (ns)")
    plt.ylabel("RMSD (nm)")
    plt.title(f"RMSD vs time – {system_id}")
    plt.tight_layout()
    rmsd_png = out_dir / "rmsd.png"
    plt.savefig(rmsd_png)
    plt.close()

    # Rg plot
    plt.figure()
    plt.plot(time_axis, rg)
    plt.xlabel("Time (ns)")
    plt.ylabel("Radius of gyration (nm)")
    plt.title(f"Radius of gyration vs time – {system_id}")
    plt.tight_layout()
    rg_png = out_dir / "radius_of_gyration.png"
    plt.savefig(rg_png)
    plt.close()

    # ------------------------------------------------------------------
    # Summary JSON
    # ------------------------------------------------------------------
    summary = {
        "system_id": system_id,
        "n_frames": int(n_frames),
        "total_time_ns": float(total_time_ns),
        "rmsd_nm": {
            "mean": rmsd_mean,
            "std": rmsd_std,
            "min": rmsd_min,
            "max": rmsd_max,
        },
        "rg_nm": {
            "mean": rg_mean,
            "std": rg_std,
            "min": rg_min,
            "max": rg_max,
        },
        "log_path": str(log_path),
        "trajectory_path": str(traj_path),
        "topology_path": str(top_path),
    }

    summary_path = out_dir / "summary.json"
    with open(summary_path, "w") as f:
        json.dump(summary, f, indent=2)

    print("✅ Analysis complete.")
    print(f"   Frames:        {n_frames}")
    print(f"   Total time:    {total_time_ns:.4f} ns")
    print(f"   RMSD (nm):     mean={rmsd_mean:.4f}, std={rmsd_std:.4f}, "
          f"min={rmsd_min:.4f}, max={rmsd_max:.4f}")
    print(f"   Rg (nm):       mean={rg_mean:.4f}, std={rg_std:.4f}, "
          f"min={rg_min:.4f}, max={rg_max:.4f}")
    print(f"   Saved RMSD plot: {rmsd_png}")
    print(f"   Saved Rg plot:   {rg_png}")
    print(f"   Saved summary:   {summary_path}")

    return summary


# -------------------------------------------------------------------------
# CLI
# -------------------------------------------------------------------------


def main() -> None:
    parser = argparse.ArgumentParser(
        description="Basic RMSD and Rg analysis for real MD systems."
    )
    parser.add_argument(
        "--system-id",
        type=str,
        required=True,
        help="System ID under data/real_systems and results/real_runs (e.g., SYSTEM_REAL_001)",
    )
    args = parser.parse_args()
    analyze_real_system(system_id=args.system_id)


if __name__ == "__main__":
    main()
