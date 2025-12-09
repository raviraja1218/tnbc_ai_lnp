#!/usr/bin/env python

"""
TNBC AI-LNP Project
Phase 1 - Week 3

Script: build_membrane_compositions.py
Purpose:
    Define CORE membrane compositions for:
    - TNBC-like membrane
    - Normal breast epithelial membrane

This is a *composition-level* definition:
- We are NOT building coordinates yet
- Just specifying lipid % for later MD system building
"""

import pandas as pd
from pathlib import Path


def get_core_membranes():
    """
    Define simplified but biologically motivated membrane compositions.
    Fractions are in mol % and sum to ~100.
    """

    membranes = [
        {
            "membrane_id": "TNBC_CORE_01",
            "type": "TNBC",
            "description": "TNBC-like membrane with higher negative charge and cholesterol",
            "POPC_mol_percent": 45,
            "POPG_mol_percent": 15,   # mimics PS exposure / negative charge
            "CHOL_mol_percent": 30,
            "SM_mol_percent": 10,
            "notes": "Simplified TNBC membrane: more anionic lipids + high cholesterol"
        },
        {
            "membrane_id": "NORMAL_CORE_01",
            "type": "Normal",
            "description": "Normal mammary epithelial membrane",
            "POPC_mol_percent": 70,
            "POPG_mol_percent": 5,
            "CHOL_mol_percent": 20,
            "SM_mol_percent": 5,
            "notes": "Simplified normal membrane: less anionic character"
        }
    ]

    return membranes


def create_membrane_composition_csv(output_path: Path) -> Path:
    membranes = get_core_membranes()
    df = pd.DataFrame(membranes)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)
    return output_path


def main():
    project_root = Path(__file__).resolve().parents[2]
    output_dir = project_root / "phase_1_md_simulations" / "data" / "membranes"
    output_csv = output_dir / "core_membrane_compositions.csv"

    path = create_membrane_composition_csv(output_csv)
    print(f"✅ CORE membrane compositions saved to: {path}")
    print("   Rows:", len(get_core_membranes()))
    print("   You can inspect with:")
    print("   head -n 10", path)


if __name__ == "__main__":
    main()
