#!/usr/bin/env python

"""
Summarize MD benchmark results for core systems.

Reads:
  phase_1_md_simulations/results/core_runs/SYSTEM_*/benchmark.txt

Outputs:
  phase_1_md_simulations/results/core_runs/core_benchmark_summary.csv
"""

from pathlib import Path
import csv
import re
import datetime


def get_project_root() -> Path:
    """Return the project root directory."""
    return Path(__file__).resolve().parents[3]  # .../tnbc_ai_lnp


def parse_benchmark_file(path: Path):
    """
    Parse a benchmark.txt file and return a dict:
    {
      'simulated_ns': float,
      'wall_time_s': float,
      'performance_ns_per_day': float
    }
    """
    data = {
        "simulated_ns": None,
        "wall_time_s": None,
        "performance_ns_per_day": None,
    }

    with open(path, "r") as f:
        for line in f:
            line = line.strip()
            if line.startswith("Simulated time"):
                # Example: "Simulated time (ns): 0.0200"
                m = re.search(r":\s*([0-9.+-Ee]+)", line)
                if m:
                    data["simulated_ns"] = float(m.group(1))
            elif line.startswith("Wall time"):
                # Example: "Wall time (s): 33.62"
                m = re.search(r":\s*([0-9.+-Ee]+)", line)
                if m:
                    data["wall_time_s"] = float(m.group(1))
            elif line.startswith("Performance"):
                # Example: "Performance (ns/day): 51.40"
                m = re.search(r":\s*([0-9.+-Ee]+)", line)
                if m:
                    data["performance_ns_per_day"] = float(m.group(1))

    return data


def main():
    project_root = get_project_root()
    results_root = project_root / "phase_1_md_simulations" / "results" / "core_runs"

    if not results_root.exists():
        print(f"❌ Results root does not exist: {results_root}")
        return

    rows = []
    for system_dir in sorted(results_root.glob("SYSTEM_*")):
        bench_path = system_dir / "benchmark.txt"
        if not bench_path.exists():
            continue

        system_id = system_dir.name
        parsed = parse_benchmark_file(bench_path)

        row = {
            "system_id": system_id,
            "simulated_ns": parsed["simulated_ns"],
            "wall_time_s": parsed["wall_time_s"],
            "performance_ns_per_day": parsed["performance_ns_per_day"],
        }
        rows.append(row)

    if not rows:
        print("⚠ No benchmark.txt files found. Nothing to summarize.")
        return

    # Output CSV
    out_path = results_root / "core_benchmark_summary.csv"
    with open(out_path, "w", newline="") as f:
        writer = csv.DictWriter(
            f,
            fieldnames=["system_id", "simulated_ns", "wall_time_s", "performance_ns_per_day"],
        )
        writer.writeheader()
        writer.writerows(rows)

    print(f"✅ Wrote summary for {len(rows)} systems to: {out_path}")

    # Append to project log
    docs_dir = project_root / "docs"
    docs_dir.mkdir(exist_ok=True)
    log_path = docs_dir / "project_log.md"
    timestamp = datetime.datetime.now().isoformat(timespec="seconds")
    with open(log_path, "a") as f:
        f.write(f"{timestamp} – Summarized core MD benchmarks ({len(rows)} systems).\n")


if __name__ == "__main__":
    main()
