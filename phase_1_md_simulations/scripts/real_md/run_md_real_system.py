#!/usr/bin/env python

"""
run_md_real_system.py

Minimal "real MD" driver to validate the Phase 1 pipeline on a real OpenMM system.

- Reads metadata from:
    phase_1_md_simulations/data/real_systems/<SYSTEM_ID>/metadata.json

- Reads input coordinates from:
    phase_1_md_simulations/data/real_systems/<SYSTEM_ID>/initial_structure.pdb

- Writes outputs to:
    phase_1_md_simulations/results/real_runs/<SYSTEM_ID>/

Currently tested on simple TIP3P waterbox + prototype real systems,
but the same structure will later be used for real LNP + membrane systems
(CHARMM/Martini, etc.).
"""

import argparse
import json
import sys
import time
from pathlib import Path
from typing import Any, Dict, List

from openmm import LangevinIntegrator, Platform, unit, XmlSerializer
from openmm.app import (
    DCDReporter,
    ForceField,
    Modeller,
    PDBFile,
    PME,
    Simulation,
    StateDataReporter,
)


# -------------------------------------------------------------------------
# Paths & I/O helpers
# -------------------------------------------------------------------------


def get_project_root() -> Path:
    """
    Return the project root directory (tnbc_ai_lnp).

    File layout assumed:
        tnbc_ai_lnp/
          phase_1_md_simulations/
            scripts/real_md/run_md_real_system.py  <-- this file
    """
    here = Path(__file__).resolve()
    # .../tnbc_ai_lnp/phase_1_md_simulations/scripts/real_md/run_md_real_system.py
    # parents[0] = real_md
    # parents[1] = scripts
    # parents[2] = phase_1_md_simulations
    # parents[3] = tnbc_ai_lnp   <-- project root
    return here.parents[3]


def load_metadata(system_id: str, project_root: Path) -> Dict[str, Any]:
    """Load JSON metadata for a real system."""
    meta_path = (
        project_root
        / "phase_1_md_simulations"
        / "data"
        / "real_systems"
        / system_id
        / "metadata.json"
    )

    if not meta_path.is_file():
        raise FileNotFoundError(f"Metadata not found for {system_id}: {meta_path}")

    with open(meta_path, "r") as f:
        metadata = json.load(f)

    return metadata


def print_metadata(metadata: Dict[str, Any]) -> None:
    """Pretty-print key metadata values."""
    print("📄 Loaded metadata:")
    for key in [
        "system_id",
        "description",
        "group",
        "membrane_type",
        "structural_lipid",
        "ionizable_lipid",
        "peg_lipid",
        "cholesterol",
        "cationic_lipid",
        "ph_helper",
        "drug",
        "drug_loading_wt_fraction",
        "notes",
    ]:
        if key in metadata:
            print(f"  {key}: {metadata[key]}")

    ff = metadata.get("forcefield", {})
    sim = metadata.get("simulation", {})
    print(f"  forcefield: {ff}")
    print(f"  simulation: {sim}")


# -------------------------------------------------------------------------
# Force field & system construction
# -------------------------------------------------------------------------


def build_forcefield(metadata: Dict[str, Any]) -> ForceField:
    """Build an OpenMM ForceField object from metadata.

    Rules:
      - Add all non-empty entries from forcefield['lipids'].
      - If using CHARMM36 (any file name containing 'charmm36'),
        DO NOT add a separate water FF (CHARMM36 already includes water).
      - Otherwise, if 'water' is set and non-empty, add it.
      - Drug GAFF2 integration will be added later once we merge GAFF2+CHARMM safely.
    """
    ff_cfg = metadata.get("forcefield", {})

    lipid_ffs = ff_cfg.get("lipids", []) or []
    water_ff = ff_cfg.get("water", "")
    drug_cfg = ff_cfg.get("drug", "")

    ff_files: List[str] = []

    # 1) Lipid / biomolecular FFs
    if isinstance(lipid_ffs, str):
        lipid_ffs = [lipid_ffs]

    for f in lipid_ffs:
        if f and str(f).strip():
            ff_files.append(str(f).strip())

    # 2) Special-case CHARMM36: it already contains TIP3P-style water
    has_charmm36 = any("charmm36" in f.lower() for f in ff_files)

    if water_ff and str(water_ff).strip() and not has_charmm36:
        ff_files.append(str(water_ff).strip())

    # 3) Drug GAFF2 support:
    # For now we DO NOT add a separate GAFF2 XML here, to avoid
    # mixing parameter sets incorrectly. Paclitaxel GAFF2 is generated and
    # stored, but will be wired into a more explicit SystemBuilder later.
    _ = drug_cfg  # placeholder so linter doesn't complain

    if not ff_files:
        raise ValueError("No forcefield files specified in metadata['forcefield'].")

    print(f"⚙️  Using ForceField files: {', '.join(ff_files)}")
    return ForceField(*ff_files)


def build_system_objects(
    pdb_path: Path, metadata: Dict[str, Any]
) -> tuple[Simulation, float]:
    """Build Simulation object and return (simulation, timestep_fs)."""
    pdb = PDBFile(str(pdb_path))

    ff = build_forcefield(metadata)

    # Use Modeller in case we want to add waters/ions later; for now, pass-through
    modeller = Modeller(pdb.topology, pdb.positions)

    sim_cfg = metadata.get("simulation", {})
    temperature_K = sim_cfg.get("temperature_K", 310.0)
    friction_per_ps = sim_cfg.get("friction_per_ps", 1.0)
    timestep_fs = sim_cfg.get("timestep_fs", 2.0)
    cutoff_nm = sim_cfg.get("cutoff_nm", 1.2)
    constraints = sim_cfg.get("constraints", "HBonds")
    pressure_bar = sim_cfg.get("pressure_bar", 1.0)

    if constraints == "HBonds":
        constraint_type = "HBonds"
    else:
        constraint_type = constraints

    system = ff.createSystem(
        modeller.topology,
        nonbondedMethod=PME,
        nonbondedCutoff=cutoff_nm * unit.nanometer,
        constraints=constraint_type,
    )

    # Optional barostat (NPT)
    if pressure_bar is not None:
        from openmm import MonteCarloBarostat

        system.addForce(
            MonteCarloBarostat(
                pressure_bar * unit.bar, temperature_K * unit.kelvin, 25
            )
        )

    integrator = LangevinIntegrator(
        temperature_K * unit.kelvin,
        friction_per_ps / unit.picosecond,
        timestep_fs * unit.femtoseconds,
    )

    # For now default to CPU; later we can auto-select CUDA if available
    platform = Platform.getPlatformByName("CPU")
    simulation = Simulation(modeller.topology, system, integrator, platform)
    simulation.context.setPositions(modeller.positions)

    return simulation, float(timestep_fs)


# -------------------------------------------------------------------------
# Main MD driver
# -------------------------------------------------------------------------


def run_md_real_system(
    system_id: str, n_steps: int, project_root: Path, report_interval: int = 1000
) -> None:
    """Run MD for a real system based on metadata and initial structure."""
    phase1_dir = project_root / "phase_1_md_simulations"

    # I/O paths
    system_dir = phase1_dir / "data" / "real_systems" / system_id
    pdb_path = system_dir / "initial_structure.pdb"

    results_dir = phase1_dir / "results" / "real_runs" / system_id
    results_dir.mkdir(parents=True, exist_ok=True)

    # Load metadata
    metadata = load_metadata(system_id, project_root)
    print("================================================================================")
    print(f"▶ Running real MD system: {system_id}")
    print("================================================================================")
    print_metadata(metadata)

    # Check PDB existence
    if not pdb_path.is_file():
        raise FileNotFoundError(
            f"❌ initial_structure.pdb not found for {system_id}: {pdb_path}\n"
            f"Please place a real LNP/MEMBRANE PDB at that location."
        )

    print(f"📁 Input PDB: {pdb_path}")

    # Build Simulation
    simulation, timestep_fs = build_system_objects(pdb_path, metadata)

    # Minimization
    print("🔧 Minimizing...")
    simulation.minimizeEnergy()

    # Reporters
    dcd_path = results_dir / "trajectory.dcd"
    log_path = results_dir / "log.txt"
    state_xml_path = results_dir / "final_state.xml"

    simulation.reporters.append(DCDReporter(str(dcd_path), report_interval))
    simulation.reporters.append(
        StateDataReporter(
            str(log_path),
            report_interval,
            step=True,
            time=True,
            potentialEnergy=True,
            temperature=True,
            progress=True,
            remainingTime=True,
            speed=True,
            totalSteps=n_steps,
            separator="\t",
        )
    )

    # Run MD
    print(f"🚀 Running MD for {n_steps} steps...")
    start_time = time.time()
    simulation.step(n_steps)
    wall_time_s = time.time() - start_time

    # Save final state via XmlSerializer (OpenMM 8+)
    state = simulation.context.getState(getPositions=True, getVelocities=True)
    with open(state_xml_path, "w") as f:
        f.write(XmlSerializer.serialize(state))

    # Basic performance stats
    total_time_ns = n_steps * timestep_fs * 1e-6  # fs → ns
    ns_per_day = (total_time_ns / wall_time_s) * (60 * 60 * 24)

    print("✅ Done!")
    print(f"   Simulated: {total_time_ns:.4f} ns")
    print(f"   Wall time: {wall_time_s:.2f} s")
    print(f"   Performance: {ns_per_day:.2f} ns/day")
    print(f"   Saved trajectory: {dcd_path}")
    print(f"   Saved log:        {log_path}")
    print(f"   Saved state:      {state_xml_path}")


def parse_args(argv: List[str]) -> argparse.Namespace:
    parser = argparse.ArgumentParser(
        description="Run real MD for a given system_id using OpenMM."
    )
    parser.add_argument(
        "--system-id",
        type=str,
        required=True,
        help="System ID under phase_1_md_simulations/data/real_systems/",
    )
    parser.add_argument(
        "--steps",
        type=int,
        default=50000,
        help="Number of MD steps to run (default: 50000)",
    )
    return parser.parse_args(argv)


def main() -> None:
    args = parse_args(sys.argv[1:])
    project_root = get_project_root()
    run_md_real_system(
        system_id=args.system_id,
        n_steps=args.steps,
        project_root=project_root,
    )


if __name__ == "__main__":
    main()
