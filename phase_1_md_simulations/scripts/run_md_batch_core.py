#!/usr/bin/env python

"""
Batch runner for Phase 1 CORE MD simulations.

- Reads core_formulations.csv
- Filters by group (e.g., self_assembly, membrane_interaction)
- Runs MD for each selected system using run_md_for_system()
"""

import argparse
import datetime
from pathlib import Path

import pandas as pd

# Import the single-system runner
from run_md_core_system import run_md_for_system


def get_project_root() -> Path:
    """Return the project root directory."""
    # This file:   .../phase_1_md_simulations/scripts/run_md_batch_core.py
    return Path(__file__).resolve().parents[2]


def load_formulations():
    """Load core_formulations.csv as a DataFrame."""
    project_root = get_project_root()
    csv_path = project_root / "phase_1_md_simulations" / "data" / "systems" / "core_formulations.csv"
    if not csv_path.exists():
        raise FileNotFoundError(f"Formulations file not found: {csv_path}")
    df = pd.read_csv(csv_path)
    return df, csv_path


def append_to_project_log(message: str):
    """Append a line to docs/project_log.md (if docs exists)."""
    project_root = get_project_root()
    docs_dir = project_root / "docs"
    docs_dir.mkdir(exist_ok=True)
    log_path = docs_dir / "project_log.md"
    timestamp = datetime.datetime.now().isoformat(timespec="seconds")
    with open(log_path, "a") as f:
        f.write(f"{timestamp} – {message}\n")


def main():
    parser = argparse.ArgumentParser(description="Batch runner for Phase 1 core MD systems.")
    parser.add_argument(
        "--group",
        type=str,
        default="self_assembly",
        help="Which group to run (self_assembly, membrane_interaction, etc.)",
    )
    parser.add_argument(
        "--max-systems",
        type=int,
        default=5,
        help="Maximum number of systems to run from this group.",
    )
    parser.add_argument(
        "--steps",
        type=int,
        default=100000,
        help="Number of MD steps per system (2 fs timestep → 100000 steps = 0.2 ns).",
    )

    args = parser.parse_args()

    df, csv_path = load_formulations()
    print(f"📄 Loaded formulations from: {csv_path}")
    print(f"   Total systems in file: {len(df)}")

    # Filter by group
    group_mask = df["group"] == args.group
    df_group = df[group_mask].copy()

    if df_group.empty:
        print(f"❌ No systems found for group = '{args.group}'. Exiting.")
        return

    # Limit to max_systems
    df_group = df_group.head(args.max_systems)

    print(f"\n🧪 Selected systems (group = {args.group}, max = {args.max_systems}):")
    for sid in df_group["system_id"]:
        print(f"   - {sid}")

    print(f"\n🚀 Starting batch MD runs: {len(df_group)} systems, {args.steps} steps each.\n")

    append_to_project_log(
        f"Batch MD start – group={args.group}, systems={len(df_group)}, steps={args.steps}"
    )

    for idx, row in df_group.iterrows():
        system_id = row["system_id"]
        print("\n" + "=" * 80)
        print(f"▶ Running system: {system_id}")
        print("=" * 80)

        try:
            run_md_for_system(system_id, args.steps)
            append_to_project_log(f"MD completed – {system_id}, steps={args.steps}")
        except Exception as e:
            print(f"❌ Error while running {system_id}: {e}")
            append_to_project_log(f"MD FAILED – {system_id}, error={e}")

    print("\n✅ Batch run finished.")


if __name__ == "__main__":
    main()
