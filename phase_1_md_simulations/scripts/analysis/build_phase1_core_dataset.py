#!/usr/bin/env python

"""
Build Phase 1 core dataset for ML from:
- core_formulations.csv  (formulation design)
- core_qc_overview.csv   (basic MD QC + performance)

Output:
- phase_1_md_simulations/results/phase1_core_dataset.csv
"""

from pathlib import Path
import pandas as pd


def main():
    # Resolve project root (tnbc_ai_lnp)
    # __file__ = .../phase_1_md_simulations/scripts/analysis/build_phase1_core_dataset.py
    # parents[0] = .../phase_1_md_simulations/scripts/analysis
    # parents[1] = .../phase_1_md_simulations/scripts
    # parents[2] = .../phase_1_md_simulations
    # parents[3] = .../tnbc_ai_lnp   <-- we want this
    project_root = Path(__file__).resolve().parents[3]

    formulations_path = project_root / "phase_1_md_simulations" / "data" / "systems" / "core_formulations.csv"
    qc_overview_path = project_root / "phase_1_md_simulations" / "results" / "analysis_qc" / "core_qc_overview.csv"
    output_path = project_root / "phase_1_md_simulations" / "results" / "phase1_core_dataset.csv"

    print("📄 Loading inputs...")
    print(f"   - Formulations: {formulations_path}")
    print(f"   - QC overview:  {qc_overview_path}")

    # Load
    df_form = pd.read_csv(formulations_path)
    df_qc = pd.read_csv(qc_overview_path)

    # Merge on system_id (inner = only systems present in both)
    print("🔗 Merging formulations with QC...")
    df = pd.merge(df_form, df_qc, on="system_id", how="inner", suffixes=("", "_qc"))

    # ===== Feature engineering =====

    # Convert Rg from Å to nm (approx particle size)
    if "rg_mean_A" in df.columns:
        df["rg_mean_nm"] = df["rg_mean_A"] / 10.0
        df["rg_std_nm"] = df["rg_std_A"] / 10.0
        df["rg_min_nm"] = df["rg_min_A"] / 10.0
        df["rg_max_nm"] = df["rg_max_A"] / 10.0
    else:
        df["rg_mean_nm"] = None
        df["rg_std_nm"] = None
        df["rg_min_nm"] = None
        df["rg_max_nm"] = None

    # Simple "stability" indicators based on RMSD stats
    if "rmsd_std_A" in df.columns:
        df["rmsd_high_variability_flag"] = df["rmsd_std_A"] > 5.0
    else:
        df["rmsd_high_variability_flag"] = False

    if "rmsd_max_A" in df.columns:
        df["rmsd_large_excursions_flag"] = df["rmsd_max_A"] > 15.0
    else:
        df["rmsd_large_excursions_flag"] = False

    # Simulated time (ns) from QC file
    if "qc_total_time_ns" in df.columns:
        df["sim_time_ns"] = df["qc_total_time_ns"]
    else:
        df["sim_time_ns"] = None

    # ===== Column ordering =====
    cols_id = [
        "system_id",
        "group",
        "membrane_type",
    ]

    cols_comp = [
        "structural_lipid",
        "ionizable_lipid",
        "peg_lipid",
        "cholesterol",
        "cationic_lipid",
        "ph_helper",
        "drug",
        "drug_loading_wt_fraction",
        "notes",
    ]

    cols_qc = [
        "qc_n_frames",
        "sim_time_ns",
        "rmsd_mean_A",
        "rmsd_std_A",
        "rmsd_min_A",
        "rmsd_max_A",
        "rg_mean_A",
        "rg_std_A",
        "rg_min_A",
        "rg_max_A",
        "rg_mean_nm",
        "rg_std_nm",
        "rg_min_nm",
        "rg_max_nm",
        "rmsd_high_variability_flag",
        "rmsd_large_excursions_flag",
    ]

    cols_perf = [
        "bench_simulated_ns",
        "bench_wall_time_s",
        "bench_performance_ns_per_day",
    ]

    # Keep only existing columns (for safety)
    def existing(cols):
        return [c for c in cols if c in df.columns]

    ordered_cols = existing(cols_id + cols_comp + cols_qc + cols_perf)
    df_ordered = df[ordered_cols].copy()

    # Save
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df_ordered.to_csv(output_path, index=False)

    print(f"✅ Phase 1 core dataset written to: {output_path}")
    print(f"   Rows: {len(df_ordered)}")
    print("   You can inspect with, for example:")
    print(f"   head -n 10 {output_path}")


if __name__ == "__main__":
    main()
