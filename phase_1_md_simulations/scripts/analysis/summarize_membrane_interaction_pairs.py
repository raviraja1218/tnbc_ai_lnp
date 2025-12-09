#!/usr/bin/env python

import os
import pandas as pd

def main():
    # DIRECT absolute path — FIXED
    dataset_path = "/home/raviraja/projects/tnbc_ai_lnp/phase_1_md_simulations/results/phase1_core_dataset.csv"
    out_path = "/home/raviraja/projects/tnbc_ai_lnp/phase_1_md_simulations/results/phase1_membrane_interaction_summary.csv"

    print("📄 Loading Phase 1 core dataset...")
    print(f"   - {dataset_path}")

    df = pd.read_csv(dataset_path)

    # Only membrane interaction systems
    df_mem = df[df["group"] == "membrane_interaction"].copy()
    print(f"   - Membrane interaction systems: {len(df_mem)} rows")

    pairs = [
        ("baseline_DSPC_MC3", "SYSTEM_011", "SYSTEM_012", "Baseline DSPC/MC3 + PTX"),
        ("DOTAP_TNBC_targeted", "SYSTEM_013", "SYSTEM_014", "DOTAP TNBC-targeted + PTX"),
        ("DOPE_helper", "SYSTEM_015", "SYSTEM_016", "DOPE helper + PTX"),
        ("DOPC_based", "SYSTEM_017", "SYSTEM_018", "DOPC LNP + PTX"),
    ]

    rows = []
    mem_ids = set(df_mem["system_id"])

    for pair_name, t_id, n_id, design_tag in pairs:
        if t_id not in mem_ids or n_id not in mem_ids:
            print(f"⚠️ Missing pair {pair_name} — skipping")
            continue

        t_row = df_mem[df_mem["system_id"] == t_id].iloc[0]
        n_row = df_mem[df_mem["system_id"] == n_id].iloc[0]

        row = {
            "pair_name": pair_name,
            "design_tag": design_tag,
            "tnbc_system_id": t_id,
            "normal_system_id": n_id,
            "tnbc_rmsd_mean_A": float(t_row["rmsd_mean_A"]),
            "normal_rmsd_mean_A": float(n_row["rmsd_mean_A"]),
            "delta_rmsd_mean_A": float(t_row["rmsd_mean_A"]) - float(n_row["rmsd_mean_A"]),
            "tnbc_rg_mean_nm": float(t_row["rg_mean_nm"]),
            "normal_rg_mean_nm": float(n_row["rg_mean_nm"]),
            "delta_rg_mean_nm": float(t_row["rg_mean_nm"]) - float(n_row["rg_mean_nm"]),
        }

        rows.append(row)

    df_out = pd.DataFrame(rows)
    df_out.to_csv(out_path, index=False)

    print(f"✅ Saved: {out_path}")
    print(df_out.head())

if __name__ == "__main__":
    main()
