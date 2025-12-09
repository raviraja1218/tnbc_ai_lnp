#!/usr/bin/env python

import os
import pandas as pd


# Use a RELATIVE path so we don't get the double "phase_1_md_simulations/phase_1_md_simulations" bug again
DATASET = os.path.join(
    "phase_1_md_simulations",
    "results",
    "phase1_core_dataset.csv",
)

OUTPUT_SUMMARY_TXT = os.path.join(
    "phase_1_md_simulations",
    "results",
    "phase1_quick_summary.txt",
)


def safe_mean(df, col):
    """Return mean if column exists and is non-empty, else None."""
    if col not in df.columns or df.empty:
        return None
    return df[col].mean()


def print_and_collect(lines, text):
    print(text)
    lines.append(text)


def main():
    summary_lines = []

    # ---------------------------------------------------------
    # 1. Load dataset
    # ---------------------------------------------------------
    print_and_collect(summary_lines, "📄 Loading Phase 1 core dataset...")
    print_and_collect(summary_lines, f"   - {os.path.abspath(DATASET)}")

    if not os.path.exists(DATASET):
        raise FileNotFoundError(f"Dataset not found at: {DATASET}")

    df = pd.read_csv(DATASET)

    # ---------------------------------------------------------
    # 2. Basic counts
    # ---------------------------------------------------------
    print_and_collect(summary_lines, "\n==============================")
    print_and_collect(summary_lines, "▶ Global overview")
    print_and_collect(summary_lines, "==============================")

    n_total = len(df)
    groups = df["group"].value_counts()
    drugs = df["drug"].value_counts()
    membranes = df["membrane_type"].fillna("none").value_counts()

    print_and_collect(summary_lines, f"🔢 Total systems: {n_total}")
    print_and_collect(summary_lines, "\n📦 Systems by group:")
    for g, c in groups.items():
        print_and_collect(summary_lines, f"   - {g}: {c}")

    print_and_collect(summary_lines, "\n🧫 Membrane types (including 'none'):")
    for m, c in membranes.items():
        print_and_collect(summary_lines, f"   - {m}: {c}")

    print_and_collect(summary_lines, "\n💊 Drug usage across systems:")
    for d, c in drugs.items():
        print_and_collect(summary_lines, f"   - {d}: {c}")

    # ---------------------------------------------------------
    # 3. Self-assembly vs membrane-interaction
    # ---------------------------------------------------------
    df_self = df[df["group"] == "self_assembly"]
    df_mem = df[df["group"] == "membrane_interaction"]

    print_and_collect(summary_lines, "\n==============================")
    print_and_collect(summary_lines, "▶ Self-assembly vs. membrane interaction")
    print_and_collect(summary_lines, "==============================")

    print_and_collect(summary_lines, f"🧪 Self-assembly systems: {len(df_self)}")
    print_and_collect(summary_lines, f"🧲 Membrane-interaction systems: {len(df_mem)}")

    # ---------------------------------------------------------
    # 4. Simulation + QC metrics
    # ---------------------------------------------------------
    print_and_collect(summary_lines, "\n==============================")
    print_and_collect(summary_lines, "▶ Simulation & QC metrics")
    print_and_collect(summary_lines, "==============================")

    # per-system ns from column if present
    sim_time_col = "sim_time_ns" if "sim_time_ns" in df.columns else "qc_total_time_ns"

    total_sim_ns = safe_mean(df, sim_time_col) * n_total if safe_mean(df, sim_time_col) is not None else None
    avg_sim_ns = safe_mean(df, sim_time_col)
    avg_rmsd = safe_mean(df, "rmsd_mean_A")
    avg_rg_nm = safe_mean(df, "rg_mean_nm")
    avg_rg_A  = safe_mean(df, "rg_mean_A")

    if total_sim_ns is not None:
        print_and_collect(summary_lines, f"⏱ Total simulated time (approx): {total_sim_ns:.3f} ns")
        print_and_collect(summary_lines, f"⏱ Mean simulated time per system: {avg_sim_ns:.4f} ns")
    else:
        print_and_collect(summary_lines, "⏱ Simulated time: columns not found.")

    if avg_rmsd is not None:
        print_and_collect(summary_lines, f"📉 Mean RMSD across all systems: {avg_rmsd:.2f} Å")

    if avg_rg_nm is not None:
        print_and_collect(summary_lines, f"📐 Mean Rg across all systems: {avg_rg_nm:.2f} nm")
    elif avg_rg_A is not None:
        print_and_collect(summary_lines, f"📐 Mean Rg across all systems: {avg_rg_A/10.0:.2f} nm (approx from Å)")

    # Group-wise QC
    for label, subset in [("Self-assembly", df_self), ("Membrane-interaction", df_mem)]:
        if subset.empty:
            continue
        print_and_collect(summary_lines, f"\n🔎 {label} systems QC:")
        r_mean = safe_mean(subset, "rmsd_mean_A")
        rg_mean = safe_mean(subset, "rg_mean_nm")
        if r_mean is not None:
            print_and_collect(summary_lines, f"   - Mean RMSD: {r_mean:.2f} Å")
        if rg_mean is not None:
            print_and_collect(summary_lines, f"   - Mean Rg:   {rg_mean:.2f} nm")

    # ---------------------------------------------------------
    # 5. Composition-level stats (lipids, helpers, cationic)
    # ---------------------------------------------------------
    print_and_collect(summary_lines, "\n==============================")
    print_and_collect(summary_lines, "▶ Composition snapshot")
    print_and_collect(summary_lines, "==============================")

    def non_empty_counts(series, label):
        non_empty = series.dropna().astype(str)
        non_empty = non_empty[non_empty.str.len() > 0]
        if non_empty.empty:
            print_and_collect(summary_lines, f"   - No {label} used.")
            return
        counts = non_empty.value_counts()
        print_and_collect(summary_lines, f"   - {label}:")
        for k, v in counts.items():
            print_and_collect(summary_lines, f"       • {k}: {v}")

    non_empty_counts(df["structural_lipid"], "structural lipids")
    non_empty_counts(df["ionizable_lipid"], "ionizable lipids")
    non_empty_counts(df["cationic_lipid"], "cationic lipids")
    non_empty_counts(df["ph_helper"], "pH / helper lipids")

    # ---------------------------------------------------------
    # 6. Write summary to text file for later use in paper/log
    # ---------------------------------------------------------
    os.makedirs(os.path.dirname(OUTPUT_SUMMARY_TXT), exist_ok=True)
    with open(OUTPUT_SUMMARY_TXT, "w") as f:
        f.write("\n".join(summary_lines))

    print_and_collect(summary_lines, f"\n✅ Quick summary written to: {os.path.abspath(OUTPUT_SUMMARY_TXT)}")


if __name__ == "__main__":
    main()
