#!/usr/bin/env python

"""
quick_summary_real.py

Quick text summary for all real MD systems (SYSTEM_REAL_XXX).

It expects:
  - per-system summaries at:
      phase_1_md_simulations/results/analysis_qc_real/SYSTEM_REAL_XXX/summary.json

Usage:
  python phase_1_md_simulations/scripts/analysis/quick_summary_real.py
"""

import json
import os
from pathlib import Path
from typing import List, Dict


def load_real_summaries(base_dir: Path) -> List[Dict]:
    """Load all summary.json files from analysis_qc_real."""
    summaries = []

    if not base_dir.exists():
        print(f"⚠️  No directory found at: {base_dir}")
        return summaries

    for entry in sorted(base_dir.iterdir()):
        if not entry.is_dir():
            continue
        system_id = entry.name
        summary_path = entry / "summary.json"
        if not summary_path.exists():
            print(f"⚠️  No summary.json for {system_id}, skipping.")
            continue

        try:
            with open(summary_path, "r") as f:
                data = json.load(f)
            data["system_id"] = system_id
            summaries.append(data)
        except Exception as e:
            print(f"⚠️  Failed to load {summary_path}: {e}")

    return summaries


def main():
    # Assume we are running from the project root (~/projects/tnbc_ai_lnp)
    base_dir = Path("phase_1_md_simulations") / "results" / "analysis_qc_real"
    output_path = (
        Path("phase_1_md_simulations")
        / "results"
        / "phase1_real_quick_summary.txt"
    )

    print("📄 Loading real MD QC summaries...")
    print(f"   - From: {base_dir}")

    summaries = load_real_summaries(base_dir)
    if not summaries:
        print("❌ No real system summaries found. Did you run analyze_real_system_basic.py?")
        return

    n_systems = len(summaries)
    total_time_ns = sum(s.get("total_time_ns", 0.0) for s in summaries)

    # Collect RMSD / Rg stats
    rmsd_means = []
    rg_means = []
    for s in summaries:
        rmsd = s.get("rmsd_nm", {})
        rg = s.get("rg_nm", {})
        if "mean" in rmsd:
            rmsd_means.append(rmsd["mean"])
        if "mean" in rg:
            rg_means.append(rg["mean"])

    mean_rmsd_all = sum(rmsd_means) / len(rmsd_means) if rmsd_means else float("nan")
    mean_rg_all = sum(rg_means) / len(rg_means) if rg_means else float("nan")

    lines = []
    lines.append("📄 Real MD QC summary")
    lines.append(f"   - Source dir: {base_dir}")
    lines.append("")
    lines.append("==============================")
    lines.append("▶ Global overview")
    lines.append("==============================")
    lines.append(f"🔢 Real systems with summaries: {n_systems}")
    lines.append(f"⏱ Total simulated time (approx): {total_time_ns:.4f} ns")
    lines.append(f"📉 Mean RMSD across real systems: {mean_rmsd_all:.3f} nm")
    lines.append(f"📐 Mean Rg across real systems:   {mean_rg_all:.3f} nm")
    lines.append("")
    lines.append("==============================")
    lines.append("▶ Per-system snapshot")
    lines.append("==============================")

    for s in summaries:
        sid = s.get("system_id", "UNKNOWN")
        n_frames = s.get("n_frames", "NA")
        t_ns = s.get("total_time_ns", "NA")
        rmsd = s.get("rmsd_nm", {})
        rg = s.get("rg_nm", {})

        rmsd_mean = rmsd.get("mean", float("nan"))
        rmsd_std = rmsd.get("std", float("nan"))
        rg_mean = rg.get("mean", float("nan"))
        rg_std = rg.get("std", float("nan"))

        lines.append(f"• {sid}")
        lines.append(f"   - frames: {n_frames}, time: {t_ns:.4f} ns")
        lines.append(
            f"   - RMSD (nm): mean={rmsd_mean:.3f}, std={rmsd_std:.3f}"
        )
        lines.append(
            f"   - Rg   (nm): mean={rg_mean:.3f}, std={rg_std:.3f}"
        )
        lines.append("")

    text = "\n".join(lines)
    print()
    print(text)

    # Write to file
    output_path.parent.mkdir(parents=True, exist_ok=True)
    with open(output_path, "w") as f:
        f.write(text)

    print(f"✅ Real MD quick summary written to: {output_path}")


if __name__ == "__main__":
    main()
