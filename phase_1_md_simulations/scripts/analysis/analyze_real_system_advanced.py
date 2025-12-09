#!/usr/bin/env python

"""
Advanced analysis for REAL MD systems (LNP + membrane + drug).

- Works on:
    phase_1_md_simulations/data/real_systems/{SYSTEM_ID}/initial_structure.pdb
    phase_1_md_simulations/results/real_runs/{SYSTEM_ID}/trajectory.dcd

- Computes:
    * Basic info: n_frames, approx total_time_ns
    * LNP radius of gyration (per-frame, mean/std)
    * Drug encapsulation metrics (if drug atoms present)
    * Optional LNP–membrane COM distance (if membrane selection matches)
    * Writes: advanced_summary.json in analysis_qc_real/{SYSTEM_ID}/

NOTE:
- For now this will mostly run on waterbox placeholders and just
  report "no drug atoms found" etc, without crashing.
- Once real LNP+drug PDBs are plugged in, the same script will
  start producing meaningful encapsulation metrics.
"""

import os
import json
import argparse
from pathlib import Path

import numpy as np
import MDAnalysis as mda
from MDAnalysis.lib import distances


# -------------------------------------------------------------------
# Helper functions
# -------------------------------------------------------------------

def get_project_root() -> Path:
    """Return the project root as the current working directory."""
    return Path(os.getcwd())


def build_paths(project_root: Path, system_id: str):
    """Build topology, trajectory, and output paths for a given system."""
    topo = (
        project_root
        / "phase_1_md_simulations"
        / "data"
        / "real_systems"
        / system_id
        / "initial_structure.pdb"
    )
    traj = (
        project_root
        / "phase_1_md_simulations"
        / "results"
        / "real_runs"
        / system_id
        / "trajectory.dcd"
    )
    outdir = (
        project_root
        / "phase_1_md_simulations"
        / "results"
        / "analysis_qc_real"
        / system_id
    )
    outdir.mkdir(parents=True, exist_ok=True)
    return topo, traj, outdir


def compute_rg_over_frames(u, ag):
    """Compute radius of gyration (nm) over all frames for a given AtomGroup."""
    rg_values = []
    for ts in u.trajectory:
        rg_values.append(ag.radius_of_gyration())  # already in nm
    rg_values = np.array(rg_values, dtype=float)
    return {
        "mean": float(rg_values.mean()),
        "std": float(rg_values.std()),
        "min": float(rg_values.min()),
        "max": float(rg_values.max()),
    }


def analyze_encapsulation(
    u,
    lnp_sel: str,
    drug_sel: str,
    cutoff_nm: float,
):
    """
    Analyze drug encapsulation relative to an LNP-like selection.

    - lnp_sel: MDAnalysis selection string for the nanoparticle (e.g. lipids)
    - drug_sel: selection for drug residues (e.g. 'resname PTX or resname DOX')
    - cutoff_nm: distance threshold (nm) for "encapsulated"

    Returns a dict with per-frame and aggregated metrics.
    """
    lnp = u.select_atoms(lnp_sel)
    drug_atoms = u.select_atoms(drug_sel)

    if lnp.n_atoms == 0 or drug_atoms.n_atoms == 0:
        return {
            "lnp_selection": lnp_sel,
            "drug_selection": drug_sel,
            "n_lnp_atoms": int(lnp.n_atoms),
            "n_drug_atoms": int(drug_atoms.n_atoms),
            "n_drug_residues": 0,
            "cutoff_nm": float(cutoff_nm),
            "frames_analyzed": 0,
            "mean_fraction_encapsulated": None,
            "std_fraction_encapsulated": None,
            "per_frame_fraction_encapsulated": [],
        }

    # Treat each drug residue as one "molecule"
    drug_residues = drug_atoms.residues
    n_drug_residues = len(drug_residues)

    fractions = []

    for ts in u.trajectory:
        lnp_com = lnp.center_of_mass()  # nm
        inside_count = 0

        for res in drug_residues:
            res_com = res.atoms.center_of_mass()
            dist = np.linalg.norm(lnp_com - res_com)
            if dist <= cutoff_nm:
                inside_count += 1

        fraction = inside_count / n_drug_residues if n_drug_residues > 0 else 0.0
        fractions.append(fraction)

    fractions = np.array(fractions, dtype=float)
    return {
        "lnp_selection": lnp_sel,
        "drug_selection": drug_sel,
        "n_lnp_atoms": int(lnp.n_atoms),
        "n_drug_atoms": int(drug_atoms.n_atoms),
        "n_drug_residues": int(n_drug_residues),
        "cutoff_nm": float(cutoff_nm),
        "frames_analyzed": int(len(fractions)),
        "mean_fraction_encapsulated": float(fractions.mean())
        if len(fractions) > 0
        else None,
        "std_fraction_encapsulated": float(fractions.std())
        if len(fractions) > 0
        else None,
        "per_frame_fraction_encapsulated": fractions.tolist(),
    }


def analyze_lnp_membrane_distance(u, lnp_sel: str, membrane_sel: str):
    """
    Compute COM–COM distance (nm) between LNP and membrane over frames.

    If either selection is empty, returns None metrics.
    """
    lnp = u.select_atoms(lnp_sel)
    mem = u.select_atoms(membrane_sel)

    if lnp.n_atoms == 0 or mem.n_atoms == 0:
        return {
            "lnp_selection": lnp_sel,
            "membrane_selection": membrane_sel,
            "n_lnp_atoms": int(lnp.n_atoms),
            "n_membrane_atoms": int(mem.n_atoms),
            "frames_analyzed": 0,
            "distance_nm": None,
            "distance_nm_series": [],
        }

    dists = []
    for ts in u.trajectory:
        lnp_com = lnp.center_of_mass()
        mem_com = mem.center_of_mass()
        dists.append(np.linalg.norm(lnp_com - mem_com))

    dists = np.array(dists, dtype=float)
    return {
        "lnp_selection": lnp_sel,
        "membrane_selection": membrane_sel,
        "n_lnp_atoms": int(lnp.n_atoms),
        "n_membrane_atoms": int(mem.n_atoms),
        "frames_analyzed": int(len(dists)),
        "distance_nm": {
            "mean": float(dists.mean()),
            "std": float(dists.std()),
            "min": float(dists.min()),
            "max": float(dists.max()),
        },
        "distance_nm_series": dists.tolist(),
    }


# -------------------------------------------------------------------
# Main
# -------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(
        description="Advanced analysis for real MD systems (LNP + membrane + drug)."
    )
    parser.add_argument(
        "--system-id",
        required=True,
        help="System ID, e.g. SYSTEM_REAL_001",
    )
    parser.add_argument(
        "--cutoff-nm",
        type=float,
        default=3.0,
        help="Cutoff (nm) for drug encapsulation distance from LNP COM.",
    )
    parser.add_argument(
        "--lnp-sel",
        type=str,
        default="all",
        help=(
            "MDAnalysis selection string for LNP-like region. "
            "Default: 'all' (works for waterboxes; refine later for real LNPs)."
        ),
    )
    parser.add_argument(
        "--drug-sel",
        type=str,
        default="resname PTX or resname DOX or resname OLA",
        help="Selection for drug residues. Default handles Paclitaxel/DOX/Olaparib.",
    )
    parser.add_argument(
        "--membrane-sel",
        type=str,
        default="resname POPC or resname POPG or resname DPPC or resname DSPC or resname CHOL",
        help="Selection for membrane-like lipids (used in membrane systems).",
    )

    args = parser.parse_args()
    system_id = args.system_id

    project_root = get_project_root()
    topo, traj, outdir = build_paths(project_root, system_id)

    print("==============================")
    print(f"▶ Advanced analysis: {system_id}")
    print("==============================")
    print(f"   - Topology:   {topo}")
    print(f"   - Trajectory: {traj}")
    print(f"   - Output dir: {outdir}")

    if not topo.exists():
        raise FileNotFoundError(f"Topology not found: {topo}")
    if not traj.exists():
        raise FileNotFoundError(f"Trajectory not found: {traj}")

    # Load trajectory
    u = mda.Universe(str(topo), str(traj))

    n_frames = len(u.trajectory)
    # For now, assume 1 ps between frames (0.001 ns), consistent with your earlier setup
    dt_ns = 0.001
    total_time_ns = n_frames * dt_ns

    # ------------------------------------------------------------------
    # 1) LNP radius of gyration (global, using lnp_sel)
    # ------------------------------------------------------------------
    lnp_group = u.select_atoms(args.lnp_sel)
    if lnp_group.n_atoms == 0:
        rg_stats = None
        print("   ⚠ No atoms found for LNP selection; skipping Rg analysis.")
    else:
        u.trajectory[0]  # rewind
        rg_stats = compute_rg_over_frames(u, lnp_group)
        print(
            f"   🔹 LNP Rg (nm): mean={rg_stats['mean']:.3f}, "
            f"std={rg_stats['std']:.3f}, min={rg_stats['min']:.3f}, max={rg_stats['max']:.3f}"
        )

    # ------------------------------------------------------------------
    # 2) Drug encapsulation
    # ------------------------------------------------------------------
    u.trajectory[0]  # rewind
    encaps = analyze_encapsulation(
        u,
        lnp_sel=args.lnp_sel,
        drug_sel=args.drug_sel,
        cutoff_nm=args.cutoff_nm,
    )
    if encaps["n_drug_atoms"] == 0:
        print("   ⚠ No drug atoms found; encapsulation metrics will be None.")
    else:
        print(
            f"   🔹 Drug encapsulation: mean fraction inside {args.cutoff_nm:.1f} nm "
            f"= {encaps['mean_fraction_encapsulated']:.3f} "
            f"(n_res={encaps['n_drug_residues']}, frames={encaps['frames_analyzed']})"
        )

    # ------------------------------------------------------------------
    # 3) LNP–membrane distance (COM–COM)
    # ------------------------------------------------------------------
    u.trajectory[0]  # rewind
    lnp_mem = analyze_lnp_membrane_distance(
        u, lnp_sel=args.lnp_sel, membrane_sel=args.membrane_sel
    )
    if lnp_mem["frames_analyzed"] == 0:
        print("   ⚠ No membrane atoms (or no LNP atoms) for COM distance; skipping.")
    else:
        d = lnp_mem["distance_nm"]
        print(
            f"   🔹 LNP–membrane COM distance (nm): "
            f"mean={d['mean']:.3f}, std={d['std']:.3f}, "
            f"min={d['min']:.3f}, max={d['max']:.3f}"
        )

    # ------------------------------------------------------------------
    # Build summary dict and write JSON
    # ------------------------------------------------------------------
    summary = {
        "system_id": system_id,
        "n_frames": int(n_frames),
        "dt_ns_assumed": float(dt_ns),
        "total_time_ns": float(total_time_ns),
        "lnp_selection": args.lnp_sel,
        "drug_selection": args.drug_sel,
        "membrane_selection": args.membrane_sel,
        "lnp_rg_nm": rg_stats,
        "drug_encapsulation": encaps,
        "lnp_membrane_distance": lnp_mem,
        "topology_path": str(topo),
        "trajectory_path": str(traj),
    }

    out_json = outdir / "advanced_summary.json"
    with open(out_json, "w") as f:
        json.dump(summary, f, indent=2)

    print("✅ Advanced analysis complete.")
    print(f"   Saved advanced summary: {out_json}")


if __name__ == "__main__":
    main()
