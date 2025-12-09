#!/usr/bin/env python

"""
Aggregate basic QC metrics for core LNP systems into a single CSV.

Inputs:
- core formulations: phase_1_md_simulations/data/systems/core_formulations.csv
- MD benchmark summary: phase_1_md_simulations/results/core_runs/core_benchmark_summary.csv (optional)
- Per-system QC JSON: phase_1_md_simulations/results/analysis_qc/SYSTEM_xxx/summary.json

Output:
- phase_1_md_simulations/results/analysis_qc/core_qc_overview.csv
"""

import os
import json
import pandas as pd

PROJECT_ROOT = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
FORMULATIONS_CSV = os.path.join(PROJECT_ROOT, "data", "systems", "core_formulations.csv")
BENCHMARK_CSV = os.path.join(PROJECT_ROOT, "results", "core_runs", "core_benchmark_summary.csv")
QC_ROOT = os.path.join(PROJECT_ROOT, "results", "analysis_qc")
OUTPUT_CSV = os.path.join(QC_ROOT, "core_qc_overview.csv")


def load_formulations():
    if not os.path.exists(FORMULATIONS_CSV):
        raise FileNotFoundError(f"Formulations file not found: {FORMULATIONS_CSV}")
    df = pd.read_csv(FORMULATIONS_CSV)
    return df


def load_benchmarks():
    if not os.path.exists(BENCHMARK_CSV):
        print(f"⚠️ Benchmark file not found (optional): {BENCHMARK_CSV}")
        return pd.DataFrame()
    df = pd.read_csv(BENCHMARK_CSV)
    return df


def load_qc_summary(system_id: str):
    """Load summary.json for a given system_id, or return None."""
    system_dir = os.path.join(QC_ROOT, system_id)
    summary_path = os.path.join(system_dir, "summary.json")
    if not os.path.exists(summary_path):
        return None

    with open(summary_path, "r") as f:
        data = json.load(f)

    # Flatten relevant fields
    out = {
        "system_id": data.get("system_id", system_id),
        "qc_n_frames": data.get("n_frames"),
        "qc_total_time_ns": data.get("total_time_ns"),
    }

    rmsd = data.get("rmsd_A", {})
    out.update({
        "rmsd_mean_A": rmsd.get("mean"),
        "rmsd_std_A": rmsd.get("std"),
        "rmsd_min_A": rmsd.get("min"),
        "rmsd_max_A": rmsd.get("max"),
    })

    rg = data.get("rg_A", {})
    out.update({
        "rg_mean_A": rg.get("mean"),
        "rg_std_A": rg.get("std"),
        "rg_min_A": rg.get("min"),
        "rg_max_A": rg.get("max"),
    })

    return out


def main():
    print("📄 Loading formulations and benchmarks...")
    formulations = load_formulations()
    benchmarks = load_benchmarks()

    records = []

    for _, row in formulations.iterrows():
        system_id = row["system_id"]

        qc = load_qc_summary(system_id)
        if qc is None:
            print(f"⚠️ No QC summary for {system_id}, skipping QC fields.")
            qc = {"system_id": system_id}

        # Start with formulation fields
        rec = {
            "system_id": system_id,
            "group": row.get("group", None),
            "membrane_type": row.get("membrane_type", None),
            "drug": row.get("drug", None),
            "drug_loading_wt_fraction": row.get("drug_loading_wt_fraction", None),
            "structural_lipid": row.get("structural_lipid", None),
            "ionizable_lipid": row.get("ionizable_lipid", None),
            "peg_lipid": row.get("peg_lipid", None),
            "cholesterol": row.get("cholesterol", None),
            "cationic_lipid": row.get("cationic_lipid", None),
            "ph_helper": row.get("ph_helper", None),
            "notes": row.get("notes", None),
        }

        # Add QC metrics
        rec.update(qc)

        # Add benchmark/performance if available
        if not benchmarks.empty and system_id in set(benchmarks["system_id"]):
            b = benchmarks[benchmarks["system_id"] == system_id].iloc[0]
            rec.update({
                "bench_simulated_ns": b.get("simulated_ns", None),
                "bench_wall_time_s": b.get("wall_time_s", None),
                "bench_performance_ns_per_day": b.get("performance_ns_per_day", None),
            })
        else:
            rec.update({
                "bench_simulated_ns": None,
                "bench_wall_time_s": None,
                "bench_performance_ns_per_day": None,
            })

        records.append(rec)

    out_df = pd.DataFrame(records)

    # Ensure QC directory exists
    os.makedirs(QC_ROOT, exist_ok=True)
    out_df.to_csv(OUTPUT_CSV, index=False)

    print(f"✅ Wrote QC overview to: {OUTPUT_CSV}")
    print(f"   Rows: {len(out_df)}")
    print("   You can inspect with:")
    print(f"   head -n 10 {OUTPUT_CSV}")


if __name__ == "__main__":
    main()
