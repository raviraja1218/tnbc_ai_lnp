#!/usr/bin/env python

"""
Build a simple TIP3P water box for SYSTEM_REAL_001.

This is just to test the real MD pipeline (run_md_real_system.py)
without needing a full LNP from CHARMM-GUI yet.
"""

from pathlib import Path

from openmm.app import Modeller, ForceField, Topology, PDBFile
from openmm import Vec3
from openmm import unit


def main():
    # Resolve project root: .../tnbc_ai_lnp
    script_path = Path(__file__).resolve()
    project_root = script_path.parents[3]

    out_pdb = (
        project_root
        / "phase_1_md_simulations"
        / "data"
        / "real_systems"
        / "SYSTEM_REAL_001"
        / "initial_structure.pdb"
    )

    print(f"🔧 Building simple TIP3P water box at: {out_pdb}")

    # Empty topology and no positions
    top = Topology()
    modeller = Modeller(top, [])

    # Use built-in OpenMM TIP3P water model
    ff = ForceField("tip3p.xml")

    # Define a cubic box ~ 6 x 6 x 6 nm
    box_size = Vec3(6.0, 6.0, 6.0) * unit.nanometer

    # addSolvent will fill the box with water molecules
    modeller.addSolvent(
        ff,
        boxSize=box_size,
    )

    out_pdb.parent.mkdir(parents=True, exist_ok=True)
    with open(out_pdb, "w") as f:
        PDBFile.writeFile(modeller.topology, modeller.positions, f)

    print("✅ Wrote waterbox initial_structure.pdb")


if __name__ == "__main__":
    main()
