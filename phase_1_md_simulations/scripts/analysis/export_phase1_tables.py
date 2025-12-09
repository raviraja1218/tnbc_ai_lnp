#!/usr/bin/env python

import os
import pandas as pd

def main():
    base_dir = "/home/raviraja/projects/tnbc_ai_lnp/phase_1_md_simulations"

    core_dataset_path = os.path.join(base_dir, "results", "phase1_core_dataset.csv")
    membrane_summary_path = os.path.join(base_dir, "results", "phase1_membrane_interaction_summary.csv")

    out_dir_tables = os.path.join(base_dir, "results", "tables")
    os.makedirs(out_dir_tables, exist_ok=True)

    print("📄 Loading Phase 1 core dataset...")
    print(f"   - {core_dataset_path}")
    df_core = pd.read_csv(core_dataset_path)

    print("📄 Loading membrane interaction summary...")
    print(f"   - {membrane_summary_path}")
    df_mem = pd.read_csv(membrane_summary_path)

    # ------------------------------------------------------------------
    # TABLE 1: Core MD & QC overview for all 18 systems
    # This can serve as an Extended Data table candidate.
    # ------------------------------------------------------------------
    # Select a clean column subset and nice order
    cols_core = [
        "system_id",
        "group",
        "membrane_type",
        "structural_lipid",
        "ionizable_lipid",
        "peg_lipid",
        "cholesterol",
        "cationic_lipid",
        "ph_helper",
        "drug",
        "drug_loading_wt_fraction",
        "notes",
        "sim_time_ns",
        "rmsd_mean_A",
        "rmsd_std_A",
        "rg_mean_nm",
        "rg_std_nm",
        "rmsd_high_variability_flag",
        "rmsd_large_excursions_flag",
        "bench_wall_time_s",
        "bench_performance_ns_per_day",
    ]

    # Some of these columns may not exist in older versions; guard gracefully
    cols_core = [c for c in cols_core if c in df_core.columns]
    df_core_table = df_core[cols_core].copy()

    # Sort by group then system_id for a nice layout
    if "group" in df_core_table.columns and "system_id" in df_core_table.columns:
        df_core_table = df_core_table.sort_values(["group", "system_id"])

    # Save as CSV
    out_core_csv = os.path.join(out_dir_tables, "phase1_table_core_md_qc.csv")
    df_core_table.to_csv(out_core_csv, index=False)
    print(f"✅ Wrote core MD/QC table (CSV): {out_core_csv}")

    # Also save a Markdown version (good for Methods / Supplement)
    out_core_md = os.path.join(out_dir_tables, "phase1_table_core_md_qc.md")
    with open(out_core_md, "w") as f:
        f.write(df_core_table.to_markdown(index=False))
    print(f"✅ Wrote core MD/QC table (Markdown): {out_core_md}")

    # ------------------------------------------------------------------
    # TABLE 2: TNBC vs Normal membrane interaction summary
    # ------------------------------------------------------------------
    # Already small and clean; just re-order columns nicely
    cols_mem = [
        "pair_name",
        "design_tag",
        "tnbc_system_id",
        "normal_system_id",
        "tnbc_rmsd_mean_A",
        "normal_rmsd_mean_A",
        "delta_rmsd_mean_A",
        "tnbc_rg_mean_nm",
        "normal_rg_mean_nm",
        "delta_rg_mean_nm",
    ]
    cols_mem = [c for c in cols_mem if c in df_mem.columns]
    df_mem_table = df_mem[cols_mem].copy()

    # Sort by pair_name for reproducibility
    if "pair_name" in df_mem_table.columns:
        df_mem_table = df_mem_table.sort_values("pair_name")

    out_mem_csv = os.path.join(out_dir_tables, "phase1_table_membrane_pairs.csv")
    df_mem_table.to_csv(out_mem_csv, index=False)
    print(f"✅ Wrote membrane interaction table (CSV): {out_mem_csv}")

    out_mem_md = os.path.join(out_dir_tables, "phase1_table_membrane_pairs.md")
    with open(out_mem_md, "w") as f:
        f.write(df_mem_table.to_markdown(index=False))
    print(f"✅ Wrote membrane interaction table (Markdown): {out_mem_md}")

    # ------------------------------------------------------------------
    # Tiny text snippet you can paste into the Results section
    # ------------------------------------------------------------------
    snippet_path = os.path.join(out_dir_tables, "phase1_membrane_interaction_text_snippet.txt")
    with open(snippet_path, "w") as f:
        f.write(
            "Membrane interaction summary (auto-generated):\n\n"
            "We compared four LNP designs across TNBC vs normal membranes. "
            "For each pair, ΔRᵍ = Rᵍ(TNBC) – Rᵍ(normal) and ΔRMSD = RMSD(TNBC) – RMSD(normal):\n\n"
        )
        for _, row in df_mem_table.iterrows():
            f.write(
                f"- {row['design_tag']}: "
                f"ΔRᵍ = {row['delta_rg_mean_nm']:.3f} nm, "
                f"ΔRMSD = {row['delta_rmsd_mean_A']:.3f} Å\n"
            )

    print(f"✅ Wrote membrane interaction text snippet: {snippet_path}")

    print("\n🎯 Phase 1 tables exported:")
    print(f"   - Core MD/QC CSV: {out_core_csv}")
    print(f"   - Core MD/QC MD:  {out_core_md}")
    print(f"   - Membrane pairs CSV: {out_mem_csv}")
    print(f"   - Membrane pairs MD:  {out_mem_md}")
    print(f"   - Text snippet:       {snippet_path}")

if __name__ == "__main__":
    main()
