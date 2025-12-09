#!/usr/bin/env python

"""
Run a CORE MD simulation for a given system_id.

Current version:
- Uses a dummy spherical "LNP" of N particles (no real chemistry yet)
- Runs on CPU (OpenMM CPU/Reference platform)
- Writes:
    - initial_structure.pdb  (for topology)
    - trajectory.dcd
    - log.txt                (step, potentialEnergy, temperature)
    - benchmark.txt          (simulated ns, wall time, ns/day)
    - state.txt              (final state)
- Output directory:
    phase_1_md_simulations/results/core_runs/<SYSTEM_ID>/
"""

import os
import json
import time
import argparse

import numpy as np
from openmm import unit, Platform, System, LangevinIntegrator, Vec3
from openmm.app import (
    Simulation,
    Topology,
    Element,
    DCDReporter,
    StateDataReporter,
    PDBFile,
)


# ---------------------------------------------------------------------------
# Helper: load metadata
# ---------------------------------------------------------------------------

def load_metadata(system_id: str):
    base_dir = "phase_1_md_simulations/data/systems"

    # Our dirs are like system_001, system_002, ...
    metadata_dir = os.path.join(base_dir, system_id.lower())
    if not os.path.isdir(metadata_dir):
        metadata_dir = os.path.join(base_dir, system_id.lower().replace("system_", "system_"))

    metadata_path = os.path.join(metadata_dir, "metadata.json")

    if not os.path.isfile(metadata_path):
        raise FileNotFoundError(f"Metadata not found for {system_id} at {metadata_path}")

    with open(metadata_path, "r") as f:
        metadata = json.load(f)
    return metadata


# ---------------------------------------------------------------------------
# Helper: build dummy system (placeholder until real LNP builder)
# ---------------------------------------------------------------------------

def build_dummy_system(n_particles: int = 300):
    """
    Create a simple OpenMM System and Topology with n_particles carbons.
    """
    system = System()
    mass = 100.0 * unit.amu  # arbitrary mass

    for _ in range(n_particles):
        system.addParticle(mass)

    # Create a simple topology: one chain, one residue, n carbon atoms
    top = Topology()
    chain = top.addChain()
    res = top.addResidue("LNP", chain)
    carbon = Element.getByAtomicNumber(6)

    for i in range(n_particles):
        top.addAtom(f"C{i+1}", carbon, res)

    return system, top


def generate_initial_positions(n_particles: int, box_size_nm: float = 10.0):
    """
    Generate random positions in a cubic box of side box_size_nm (nm).
    Returns:
      positions: Quantity with shape (n_particles, 3) in nanometers
      box_size_nm: float
    """
    coords = np.zeros((n_particles, 3), dtype=float)

    # random positions in [0, box_size_nm)
    rng = np.random.default_rng()
    coords[:, 0] = rng.random(n_particles) * box_size_nm
    coords[:, 1] = rng.random(n_particles) * box_size_nm
    coords[:, 2] = rng.random(n_particles) * box_size_nm

    positions = coords * unit.nanometer
    return positions, box_size_nm


# ---------------------------------------------------------------------------
# Main MD function
# ---------------------------------------------------------------------------

def run_md_for_system(system_id: str, n_steps: int):
    metadata = load_metadata(system_id)

    print(f"📄 Loaded metadata for {system_id}:")
    for k, v in metadata.items():
        print(f"  {k}: {v}")

    # Output directory
    out_dir = os.path.join("phase_1_md_simulations", "results", "core_runs", system_id)
    os.makedirs(out_dir, exist_ok=True)
    print(f"📁 Output directory: {out_dir}")

    # Build dummy system + topology
    n_particles = 300  # small placeholder system
    system, topology = build_dummy_system(n_particles)

    # Generate positions and box size
    positions, box_size_nm = generate_initial_positions(n_particles, box_size_nm=10.0)

    # Periodic box (Vec3 wants plain numbers; multiply by unit.nanometer)
    system.setDefaultPeriodicBoxVectors(
        Vec3(box_size_nm, 0.0, 0.0) * unit.nanometer,
        Vec3(0.0, box_size_nm, 0.0) * unit.nanometer,
        Vec3(0.0, 0.0, box_size_nm) * unit.nanometer,
    )

    # Integrator (2 fs)
    temperature = 310.0 * unit.kelvin
    friction = 1.0 / unit.picosecond
    timestep = 2.0 * unit.femtoseconds
    integrator = LangevinIntegrator(temperature, friction, timestep)

    # Platform: CPU (fallback to Reference)
    try:
        platform = Platform.getPlatformByName("CPU")
    except Exception:
        platform = Platform.getPlatformByName("Reference")

    simulation = Simulation(topology, system, integrator, platform)
    simulation.context.setPositions(positions)

    # Save initial structure for analysis topology
    initial_pdb_path = os.path.join(out_dir, "initial_structure.pdb")
    with open(initial_pdb_path, "w") as f:
        PDBFile.writeFile(simulation.topology, positions, f)
    print(f"💾 Saved initial structure: {initial_pdb_path}")

    # Output paths
    dcd_path = os.path.join(out_dir, "trajectory.dcd")
    log_path = os.path.join(out_dir, "log.txt")
    state_path = os.path.join(out_dir, "state.txt")
    benchmark_path = os.path.join(out_dir, "benchmark.txt")

    # Reporters
    simulation.reporters.append(DCDReporter(dcd_path, 100))

    # Simple StateDataReporter: no speed/ETA → no totalSteps needed
    simulation.reporters.append(
        StateDataReporter(
            log_path,
            100,
            step=True,
            potentialEnergy=True,
            temperature=True,
        )
    )

    # Minimize
    print("🔧 Minimizing...")
    simulation.minimizeEnergy(maxIterations=100)

    # Run MD
    print(f"🚀 Running MD for {n_steps} steps...")
    start = time.time()
    simulation.step(n_steps)
    end = time.time()

    # Final state
    state = simulation.context.getState(getPositions=True, getVelocities=True, getEnergy=True)
    with open(state_path, "w") as f:
        f.write(str(state))

    # Benchmark
    simulated_ps = n_steps * 0.002  # 2 fs per step
    simulated_ns = simulated_ps / 1000.0
    wall_time_s = end - start
    ns_per_day = (simulated_ns / wall_time_s) * 86400.0

    with open(benchmark_path, "w") as f:
        f.write(f"Simulated time (ns): {simulated_ns:.4f}\n")
        f.write(f"Wall time (s): {wall_time_s:.2f}\n")
        f.write(f"Performance (ns/day): {ns_per_day:.2f}\n")

    print("✅ Done!")
    print(f"   Simulated: {simulated_ns:.4f} ns")
    print(f"   Wall time: {wall_time_s:.2f} s")
    print(f"   Performance: {ns_per_day:.2f} ns/day")
    print(f"   Saved to: {out_dir}")


# ---------------------------------------------------------------------------
# CLI
# ---------------------------------------------------------------------------

def main():
    parser = argparse.ArgumentParser(description="Run core MD for a given system.")
    parser.add_argument("--system-id", type=str, required=True, help="System ID (e.g., SYSTEM_001)")
    parser.add_argument("--steps", type=int, default=10000, help="Number of MD steps (default: 10000)")
    args = parser.parse_args()

    run_md_for_system(args.system_id, args.steps)


if __name__ == "__main__":
    main()
