"""
TNBC AI-LNP - GPU/CPU Benchmark Script (OpenMM)

Tries CUDA first. If creating the Simulation/Context fails
(e.g., CUDA_ERROR_UNSUPPORTED_PTX_VERSION), falls back to CPU.

Outputs:
- openmm_test_results.txt
- benchmark_results.csv
"""

import io
import sys
import time
import csv
from datetime import datetime

import openmm as mm
from openmm import (
    Platform,
    LangevinIntegrator,
    System,
    Vec3,
    unit,
)
from openmm.app import Topology, Simulation, Element


def run_openmm_test(output_txt="openmm_test_results.txt"):
    """Run OpenMM's testInstallation() and save output."""
    import openmm.testInstallation as testInstallation

    buf = io.StringIO()
    old_stdout = sys.stdout
    sys.stdout = buf
    try:
        testInstallation.main()
    finally:
        sys.stdout = old_stdout

    text = buf.getvalue()
    with open(output_txt, "w") as f:
        f.write(text)

    print("Saved OpenMM test output to", output_txt)


def create_dummy_system(n_particles=2000):
    """
    Create a simple system with n_particles carbon atoms
    in a single residue, with deterministic positions.
    """
    system = System()
    mass = 12.0 * unit.amu  # carbon-like

    topology = Topology()
    chain = topology.addChain()
    residue = topology.addResidue("DUM", chain)
    element = Element.getByAtomicNumber(6)

    positions = []

    box_size = 5.0 * unit.nanometer
    for i in range(n_particles):
        system.addParticle(mass)
        topology.addAtom(f"C{i}", element, residue)
        positions.append(
            Vec3(
                box_size * (i % 10) / 10.0,
                box_size * ((i // 10) % 10) / 10.0,
                box_size * (i // 100) / 10.0,
            )
        )

    return system, topology, positions


def get_platform_by_name(name: str):
    """Return (platform, properties_dict, name) for given platform name."""
    for i in range(Platform.getNumPlatforms()):
        p = Platform.getPlatform(i)
        if p.getName() == name:
            if name == "CUDA":
                return p, {"Precision": "mixed"}, "CUDA"
            else:
                return p, {}, name
    raise RuntimeError(f"Platform {name} not found in this OpenMM install.")


def build_simulation_on_platform(system, topology, integrator, platform_name):
    """
    Try to build a Simulation on the given platform.
    Returns (simulation, platform_used_name).
    """
    platform, properties, name = get_platform_by_name(platform_name)
    print(f"Trying to build Simulation on {name} platform...")
    sim = Simulation(topology, system, integrator, platform, properties)
    return sim, name


def benchmark_md(
    steps=5000,
    temperature=300.0 * unit.kelvin,
    timestep=2.0 * unit.femtoseconds,
    output_csv="benchmark_results.csv",
):
    """Run a simple MD benchmark, preferring CUDA but falling back to CPU."""

    print("Creating dummy system...")
    system, topology, positions = create_dummy_system(n_particles=2000)

    integrator = LangevinIntegrator(
        temperature,
        1.0 / unit.picosecond,
        timestep,
    )

    simulation = None
    platform_name_used = None

    # 1) Try CUDA first
    try:
        simulation, platform_name_used = build_simulation_on_platform(
            system, topology, integrator, "CUDA"
        )
        print("Successfully built Simulation on CUDA.")
    except (RuntimeError, mm.OpenMMException) as e:
        print("Failed to use CUDA platform:", e)
        print("Falling back to CPU platform...")
        simulation = None

    # 2) If CUDA failed, try CPU
    if simulation is None:
        simulation, platform_name_used = build_simulation_on_platform(
            system, topology, integrator, "CPU"
        )
        print("Successfully built Simulation on CPU.")

    print(f"Setting positions and minimizing on {platform_name_used}...")
    simulation.context.setPositions(positions)
    simulation.minimizeEnergy(maxIterations=10)

    print("Equilibrating...")
    simulation.context.setVelocitiesToTemperature(temperature)

    print(f"Running {steps} MD steps for benchmark on {platform_name_used}...")
    start = time.time()
    simulation.step(steps)
    end = time.time()

    elapsed = end - start
    sim_time_ps = steps * timestep.value_in_unit(unit.picoseconds)
    sim_time_ns = sim_time_ps / 1000.0
    ns_per_day = sim_time_ns / (elapsed / 86400.0) if elapsed > 0 else 0.0

    print(f"Simulated time: {sim_time_ns:.3f} ns")
    print(f"Wall time: {elapsed:.2f} s")
    print(f"Performance: {ns_per_day:.2f} ns/day on {platform_name_used}")

    with open(output_csv, "w", newline="") as f:
        writer = csv.writer(f)
        writer.writerow(
            [
                "timestamp",
                "platform",
                "steps",
                "sim_time_ns",
                "wall_time_s",
                "ns_per_day",
            ]
        )
        writer.writerow(
            [
                datetime.now().isoformat(),
                platform_name_used,
                steps,
                f"{sim_time_ns:.4f}",
                f"{elapsed:.4f}",
                f"{ns_per_day:.4f}",
            ]
        )

    print("Benchmark results saved to", output_csv)


if __name__ == "__main__":
    # 1. Test OpenMM installation & platforms
    run_openmm_test("openmm_test_results.txt")

    # 2. Run MD benchmark with fallback
    benchmark_md(steps=5000, output_csv="benchmark_results.csv")
