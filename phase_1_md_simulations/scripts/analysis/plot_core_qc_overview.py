#!/usr/bin/env python

"""
Quick QC plots for Phase 1 core systems:
- rmsd_mean_A vs system_id
- rg_mean (nm) vs system_id (computed from rg_mean_A / 10)

Output:
phase_1_md_simulations/results/analysis_qc/qc_overview_rmsd_rg.png
"""

from pathlib import Path
import pandas as pd
import matplotlib.pyplot as plt


def main():
    # project_root = .../tnbc_ai_lnp
    project_root = Path(__file__).resolve().parents[3]
    qc_path = (
        project_root
        / "phase_1_md_simulations"
        / "results"
        / "analysis_qc"
        / "core_qc_overview.csv"
    )
    out_path = (
        project_root
        / "phase_1_md_simulations"
        / "results"
        / "analysis_qc"
        / "qc_overview_rmsd_rg.png"
    )

    print(f"📄 Loading QC overview from: {qc_path}")
    df = pd.read_csv(qc_path)

    # Sort systems numerically by id
    df["system_num"] = df["system_id"].str.replace("SYSTEM_", "", regex=False).astype(int)
    df = df.sort_values("system_num")

    # Compute Rg in nm from Å (if rg_mean_A exists)
    if "rg_mean_A" not in df.columns:
        raise KeyError(
            "Column 'rg_mean_A' not found in core_qc_overview.csv. "
            "Make sure aggregate_core_qc.py has been run."
        )

    df["rg_mean_nm"] = df["rg_mean_A"] / 10.0

    fig, ax1 = plt.subplots(figsize=(10, 5))

    # X-axis = system IDs
    x = df["system_id"]

    # Left y-axis: RMSD (Å)
    ax1.set_xlabel("System ID")
    ax1.set_ylabel("RMSD mean (Å)")
    ax1.plot(x, df["rmsd_mean_A"], marker="o")
    ax1.tick_params(axis="x", rotation=45)

    # Right y-axis: Rg (nm)
    ax2 = ax1.twinx()
    ax2.set_ylabel("Rg mean (nm)")
    ax2.plot(x, df["rg_mean_nm"], marker="s", linestyle="--")

    fig.tight_layout()
    out_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(out_path, dpi=300)
    plt.close(fig)

    print(f"✅ Saved QC overview plot: {out_path}")


if __name__ == "__main__":
    main()
