#!/usr/bin/env python3
"""
export_phase1_real_tables.py

Export Phase 1 *real MD* tables and a short text snippet.

Inputs:
  - phase1_real_core_dataset.csv
  - phase1_real_membrane_pair_summary.csv (if present)

Outputs (under results/tables_real):
  - phase1_real_table_core_md_qc.csv
  - phase1_real_table_core_md_qc.md
  - phase1_real_table_membrane_pair.csv        (if pair file exists)
  - phase1_real_table_membrane_pair.md         (if pair file exists)
  - phase1_real_membrane_pair_text_snippet.txt (if pair file exists)
"""

from pathlib import Path
import sys

import pandas as pd


def main():
    project_root = Path(__file__).resolve().parents[3]
    results_dir = project_root / "phase_1_md_simulations" / "results"
    tables_dir = results_dir / "tables_real"
    tables_dir.mkdir(parents=True, exist_ok=True)

    real_core_path = results_dir / "phase1_real_core_dataset.csv"
    real_pair_path = results_dir / "phase1_real_membrane_pair_summary.csv"

    print("📄 Loading Phase 1 REAL core dataset...")
    print(f"   - {real_core_path}")

    if not real_core_path.exists():
        print(f"❌ Real core dataset not found: {real_core_path}")
        sys.exit(1)

    df_core = pd.read_csv(real_core_path)

    # Select a subset of columns for a clean methods/results table
    core_cols = [
        "system_id",
        "group",
        "membrane_type",
        "description",
        "drug",
        "drug_loading_wt_fraction",
        "qc_n_frames",
        "qc_total_time_ns",
        "rmsd_mean_nm",
        "rmsd_std_nm",
        "rg_mean_nm",
        "rg_std_nm",
    ]
    core_cols = [c for c in core_cols if c in df_core.columns]
    df_core_table = df_core[core_cols].sort_values("system_id")

    core_csv_out = tables_dir / "phase1_real_table_core_md_qc.csv"
    core_md_out = tables_dir / "phase1_real_table_core_md_qc.md"

    df_core_table.to_csv(core_csv_out, index=False)
    try:
        core_md_out.write_text(df_core_table.to_markdown(index=False))
    except ImportError:
        # fallback: simple CSV-like text
        core_md_out.write_text(df_core_table.to_csv(index=False))

    print(f"✅ Wrote REAL core MD/QC table (CSV): {core_csv_out}")
    print(f"✅ Wrote REAL core MD/QC table (Markdown): {core_md_out}")

    # If we also have the real TNBC vs Normal membrane pair summary
    if real_pair_path.exists():
        print("📄 Loading REAL membrane pair summary...")
        print(f"   - {real_pair_path}")
        df_pair = pd.read_csv(real_pair_path)

        pair_csv_out = tables_dir / "phase1_real_table_membrane_pair.csv"
        pair_md_out = tables_dir / "phase1_real_table_membrane_pair.md"
        text_snippet_out = tables_dir / "phase1_real_membrane_pair_text_snippet.txt"

        df_pair.to_csv(pair_csv_out, index=False)
        try:
            pair_md_out.write_text(df_pair.to_markdown(index=False))
        except ImportError:
            pair_md_out.write_text(df_pair.to_csv(index=False))

        # build short text snippet describing ΔRMSD/ΔRg
        row = df_pair.iloc[0]
        snippet_lines = [
            "Real TNBC vs normal membrane pair (placeholder waterbox systems)\n",
            f"- TNBC system: {row['tnbc_system_id']}",
            f"- Normal system: {row['normal_system_id']}",
            "",
            f"Mean RMSD (TNBC vs Normal): {row['tnbc_rmsd_mean_nm']:.3f} vs {row['normal_rmsd_mean_nm']:.3f} nm "
            f"(Δ = {row['delta_rmsd_mean_nm']:.4f} nm)",
            f"Mean Rg (TNBC vs Normal):   {row['tnbc_rg_mean_nm']:.3f} vs {row['normal_rg_mean_nm']:.3f} nm "
            f"(Δ = {row['delta_rg_mean_nm']:.4f} nm)",
            "",
            "(Note: these are TIP3P waterbox placeholder systems; replace with real LNP+membrane coordinates later.)\n",
        ]
        text_snippet_out.write_text("\n".join(snippet_lines))

        print(f"✅ Wrote REAL membrane pair table (CSV): {pair_csv_out}")
        print(f"✅ Wrote REAL membrane pair table (Markdown): {pair_md_out}")
        print(f"✅ Wrote REAL membrane pair text snippet: {text_snippet_out}")
    else:
        print("ℹ️ No REAL membrane pair summary found; skipping pair tables.")

    print("\n🎯 Phase 1 REAL tables exported:")
    print(f"   - Core MD/QC CSV: {core_csv_out}")
    print(f"   - Core MD/QC MD:  {core_md_out}")
    if real_pair_path.exists():
        print(f"   - Membrane pair CSV: {pair_csv_out}")
        print(f"   - Membrane pair MD:  {pair_md_out}")
        print(f"   - Text snippet:       {text_snippet_out}")


if __name__ == "__main__":
    main()
