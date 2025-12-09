#!/usr/bin/env python

"""
TNBC AI-LNP Project
Phase 1 - MD Test

Script: run_md_test_system_001.py

Purpose:
    - Read SYSTEM_001 metadata
    - Build a simple dummy MD system (LJ particles in a box)
    - Run a short MD simulation on CPU
    - Write trajectory + log files

NOTE:
    This is NOT a physical LNP yet. It is just to:
      1) Verify OpenMM works reliably on CPU
      2) Test our results folder structure
      3) Establish a pattern for future real systems
"""

import json
from pathlib import Path
import time

import openmm as mm
from openmm import unit, app

from md_config import get_project_root, get_results_dir, get_cpu_platform


def load_metadata_system_001():
    root = get_project_root()
    meta_path = root / "phase_1_md_simulations" / "data" / "systems" / "system_001" / "metadata.json"
    with meta_path.open("r") as f:
        meta = json.load(f)
    return meta


def build_dummy_system(num_particles=100, box_size=5.0 * unit.nanometer):
    """
    Build a minimal Lennard-Jones fluid as a test system.

    - All particles have same mass
    - Simple NonbondedForce with LJ + Coulomb (q=0)
    - Periodic box of given size
    """

    system = mm.System()

    # Particle mass: arbitrary value ~39 amu (argon-like)
    mass = 39.9 * unit.dalton

    # Create particles
    for _ in range(num_particles):
        system.addParticle(mass)

    # NonbondedForce for LJ interactions
    nb = mm.NonbondedForce()
    nb.setNonbondedMethod(mm.NonbondedForce.CutoffPeriodic)
    nb.setCutoffDistance(1.0 * unit.nanometer)

    # LJ parameters (sigma, epsilon) and q=0
    sigma = 0.34 * unit.nanometer
    epsilon = 0.996 * unit.kilojoule_per_mole

    for _ in range(num_particles):
        nb.addParticle(charge=0.0 * unit.elementary_charge,
                       sigma=sigma,
                       epsilon=epsilon)

    system.addForce(nb)

    # Periodic box vectors
    a = box_size
    system.setDefaultPeriodicBoxVectors(
        mm.Vec3(a, 0.0 * unit.nanometer, 0.0 * unit.nanometer),
        mm.Vec3(0.0 * unit.nanometer, a, 0.0 * unit.nanometer),
        mm.Vec3(0.0 * unit.nanometer, 0.0 * unit.nanometer, a),
    )

    # Random initial positions on a cubic lattice
    positions = []
    import numpy as np

    n_side = int(round(num_particles ** (1.0 / 3.0)))  # ~cube
    spacing = box_size / n_side

    x_vals = [i * spacing for i in range(n_side)]
    coords = []
    for x in x_vals:
        for y in x_vals:
            for z in x_vals:
                coords.append((x, y, z))
                if len(coords) == num_particles:
                    break
            if len(coords) == num_particles:
                break
        if len(coords) == num_particles:
            break

    for (x, y, z) in coords:
        positions.append(mm.Vec3(x, y, z))

    return system, positions


def run_md_test(metadata):
    root = get_project_root()
    results_root = get_results_dir()
    out_dir = results_root / "test_systems" / "system_001"
    out_dir.mkdir(parents=True, exist_ok=True)

    # MD parameters
    temperature = 310 * unit.kelvin
    friction = 1.0 / unit.picosecond
    timestep = 2.0 * unit.femtosecond
    n_steps = 5000  # Short test run

    # Build system
    system, positions = build_dummy_system()

    # Integrator
    integrator = mm.LangevinIntegrator(temperature, friction, timestep)

    # Platform (CPU only for now)
    platform = get_cpu_platform()

    # Create Simulation
    topology = app.Topology()  # dummy topology with no bonds
    # We'll make a very simple topology with num_particles atoms in a single residue

    chain = topology.addChain()
    res = topology.addResidue("DUM", chain)
    for i in range(system.getNumParticles()):
        topology.addAtom(f"A{i+1}", app.Element.getByAtomicNumber(6), res)

    simulation = app.Simulation(topology, system, integrator, platform)

    # Set positions
    simulation.context.setPositions(positions)

    # Reporters
    dcd_path = out_dir / "trajectory.dcd"
    log_path = out_dir / "log.txt"
    state_path = out_dir / "state.txt"

    simulation.reporters.append(app.DCDReporter(str(dcd_path), 100))
    simulation.reporters.append(app.StateDataReporter(
        str(log_path),
        100,
        step=True,
        potentialEnergy=True,
        temperature=True,
        speed=True,
        progress=True,
        remainingTime=True,
        totalSteps=n_steps,
        separator="\t",
    ))

    # Minimize
    print("🔧 Minimizing energy...")
    simulation.minimizeEnergy()

    # Run MD
    print(f"🚀 Running MD test for {n_steps} steps on CPU...")
    start = time.time()
    simulation.step(n_steps)
    end = time.time()

    # Save final state
    state = simulation.context.getState(getPositions=True, getVelocities=True)
    with state_path.open("w") as f:
        f.write(str(state))

    wall_time = end - start
    sim_time_ns = n_steps * timestep.value_in_unit(unit.picosecond) / 1000.0
    ns_per_day = sim_time_ns / (wall_time / 86400.0)

    # Save simple benchmark
    bench_path = out_dir / "benchmark.txt"
    with bench_path.open("w") as f:
        f.write(f"Simulated time (ns): {sim_time_ns:.4f}\n")
        f.write(f"Wall time (s): {wall_time:.2f}\n")
        f.write(f"Performance (ns/day): {ns_per_day:.2f}\n")

    print("✅ MD test completed.")
    print(f"   Simulated time: {sim_time_ns:.4f} ns")
    print(f"   Wall time: {wall_time:.2f} s")
    print(f"   Performance: {ns_per_day:.2f} ns/day")
    print(f"   Outputs in: {out_dir}")


def main():
    meta = load_metadata_system_001()
    print("Loaded metadata for SYSTEM_001:")
    for k, v in meta.items():
        print(f"  {k}: {v}")
    run_md_test(meta)


if __name__ == "__main__":
    main()
