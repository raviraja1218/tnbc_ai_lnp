#!/usr/bin/env python

import os
import pandas as pd
import matplotlib.pyplot as plt

def main():
    base_dir = "/home/raviraja/projects/tnbc_ai_lnp/phase_1_md_simulations"
    summary_path = os.path.join(base_dir, "results", "phase1_membrane_interaction_summary.csv")
    out_dir = os.path.join(base_dir, "results", "analysis_qc")
    os.makedirs(out_dir, exist_ok=True)

    print("📄 Loading membrane interaction summary...")
    print(f"   - {summary_path}")
    df = pd.read_csv(summary_path)

    # Sort for nicer ordering (baseline first)
    pair_order = ["baseline_DSPC_MC3", "DOTAP_TNBC_targeted", "DOPE_helper", "DOPC_based"]
    df["pair_name"] = pd.Categorical(df["pair_name"], categories=pair_order, ordered=True)
    df = df.sort_values("pair_name")

    labels = df["design_tag"].tolist()
    x = range(len(df))

    # 1) ΔRg bar plot (TNBC - Normal)
    plt.figure(figsize=(8, 5))
    plt.bar(x, df["delta_rg_mean_nm"])
    plt.axhline(0.0, linestyle="--")
    plt.xticks(x, labels, rotation=20, ha="right")
    plt.ylabel("ΔRᵍ (nm)  =  TNBC – Normal")
    plt.title("TNBC vs Normal: LNP Compactness Changes")
    plt.tight_layout()
    out_rg = os.path.join(out_dir, "membrane_pairs_delta_rg.png")
    plt.savefig(out_rg, dpi=300)
    plt.close()
    print(f"✅ Saved ΔRg plot: {out_rg}")

    # 2) ΔRMSD bar plot
    plt.figure(figsize=(8, 5))
    plt.bar(x, df["delta_rmsd_mean_A"])
    plt.axhline(0.0, linestyle="--")
    plt.xticks(x, labels, rotation=20, ha="right")
    plt.ylabel("ΔRMSD (Å)  =  TNBC – Normal")
    plt.title("TNBC vs Normal: LNP Structural Perturbation")
    plt.tight_layout()
    out_rmsd = os.path.join(out_dir, "membrane_pairs_delta_rmsd.png")
    plt.savefig(out_rmsd, dpi=300)
    plt.close()
    print(f"✅ Saved ΔRMSD plot: {out_rmsd}")

    # 3) Optional text summary to console
    print("\n🔎 Numeric summary:")
    print(df[[
        "pair_name",
        "design_tag",
        "delta_rg_mean_nm",
        "delta_rmsd_mean_A"
    ]])

if __name__ == "__main__":
    main()
