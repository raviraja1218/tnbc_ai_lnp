#!/usr/bin/env python3
"""
aggregate_real_qc.py

Aggregate QC summaries for real MD systems
(e.g., SYSTEM_REAL_001, SYSTEM_REAL_TNBC_001, SYSTEM_REAL_NORMAL_001)
into a single CSV, similar to phase1_core_dataset.csv.

Output:
    phase_1_md_simulations/results/phase1_real_core_dataset.csv
"""

import json
import sys
from pathlib import Path

import pandas as pd


def load_real_summary(summary_path: Path) -> dict:
    with open(summary_path, "r") as f:
        data = json.load(f)
    return data


def load_metadata(meta_path: Path) -> dict:
    if not meta_path.exists():
        return {}
    with open(meta_path, "r") as f:
        return json.load(f)


def main():
    project_root = Path(__file__).resolve().parents[3]
    qc_dir = project_root / "phase_1_md_simulations" / "results" / "analysis_qc_real"
    real_data_dir = project_root / "phase_1_md_simulations" / "data" / "real_systems"
    out_path = project_root / "phase_1_md_simulations" / "results" / "phase1_real_core_dataset.csv"

    print("📄 Aggregating real MD QC summaries...")
    print(f"   - QC dir: {qc_dir}")
    print(f"   - Metadata dir: {real_data_dir}")

    if not qc_dir.exists():
        print(f"❌ QC directory does not exist: {qc_dir}")
        sys.exit(1)

    rows = []
    for system_dir in sorted(qc_dir.glob("SYSTEM_REAL*")):
        summary_path = system_dir / "summary.json"
        if not summary_path.exists():
            print(f"⚠️ Skipping {system_dir.name}: no summary.json")
            continue

        sdata = load_real_summary(summary_path)
        system_id = sdata.get("system_id", system_dir.name)

        meta_path = real_data_dir / system_id / "metadata.json"
        mdata = load_metadata(meta_path)

        # Basic metadata fields (use .get with None defaults)
        row = {
            "system_id": system_id,
            "group": mdata.get("group"),
            "membrane_type": mdata.get("membrane_type"),
            "description": mdata.get("description"),
            "structural_lipid": mdata.get("structural_lipid"),
            "ionizable_lipid": mdata.get("ionizable_lipid"),
            "peg_lipid": mdata.get("peg_lipid"),
            "cholesterol": mdata.get("cholesterol"),
            "cationic_lipid": mdata.get("cationic_lipid"),
            "ph_helper": mdata.get("ph_helper"),
            "drug": mdata.get("drug"),
            "drug_loading_wt_fraction": mdata.get("drug_loading_wt_fraction"),
            "notes": mdata.get("notes"),
        }

        # QC fields
        row.update(
            {
                "qc_n_frames": sdata.get("n_frames"),
                "qc_total_time_ns": sdata.get("total_time_ns"),
                "rmsd_mean_nm": sdata.get("rmsd_nm", {}).get("mean"),
                "rmsd_std_nm": sdata.get("rmsd_nm", {}).get("std"),
                "rmsd_min_nm": sdata.get("rmsd_nm", {}).get("min"),
                "rmsd_max_nm": sdata.get("rmsd_nm", {}).get("max"),
                "rg_mean_nm": sdata.get("rg_nm", {}).get("mean"),
                "rg_std_nm": sdata.get("rg_nm", {}).get("std"),
                "rg_min_nm": sdata.get("rg_nm", {}).get("min"),
                "rg_max_nm": sdata.get("rg_nm", {}).get("max"),
                "log_path": sdata.get("log_path"),
                "trajectory_path": sdata.get("trajectory_path"),
                "topology_path": sdata.get("topology_path"),
            }
        )

        rows.append(row)

    if not rows:
        print("⚠️ No real QC summaries found. Nothing to write.")
        sys.exit(0)

    df = pd.DataFrame(rows).sort_values("system_id")

    out_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(out_path, index=False)

    print(f"✅ Real core dataset written to: {out_path}")
    print(f"   Rows: {len(df)}")
    print("   You can inspect with, for example:")
    print(f"   head -n 10 {out_path}")


if __name__ == "__main__":
    main()
