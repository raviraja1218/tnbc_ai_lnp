#!/usr/bin/env python

"""
TNBC AI-LNP Project
Phase 1 - Week 3

Script: build_lnp_systems_core.py
Purpose:
    Define CORE LNP formulations (metadata only) for:
    - Self-assembly simulations
    - Membrane interaction simulations

This script does NOT create coordinates or OpenMM systems yet.
It only creates:
    - core_formulations.csv
    - per-system folders with metadata.json

Later, MD builder scripts will read these definitions to build actual systems.
"""

import json
from pathlib import Path
import pandas as pd


def define_core_formulations():
    """
    Manually define ~20 core LNP systems.
    Each row corresponds to a planned simulation.

    Fields:
    - system_id: unique ID (SYSTEM_001, etc.)
    - group: 'self_assembly' or 'membrane_interaction'
    - membrane_type: 'none', 'TNBC', 'Normal'
    - structural_lipid
    - ionizable_lipid
    - peg_lipid
    - cholesterol
    - cationic_lipid (optional)
    - ph_helper (optional)
    - drug
    - drug_loading_wt_fraction (approx 0.05–0.15)
    - notes
    """

    systems = []

    # ---- Group A: Self-assembly (10 systems) ----
    # Baseline clinical-like formulations with different drugs
    base_self_assembly = [
        {
            "system_id": "SYSTEM_001",
            "structural_lipid": "DSPC",
            "ionizable_lipid": "DLin-MC3-DMA",
            "peg_lipid": "DSPE-PEG2000",
            "cholesterol": "Cholesterol",
            "cationic_lipid": "",
            "ph_helper": "",
            "drug": "Paclitaxel",
            "drug_loading_wt_fraction": 0.08,
            "notes": "Baseline LNP: DSPC/MC3/CHOL/PEG + PTX"
        },
        {
            "system_id": "SYSTEM_002",
            "structural_lipid": "DSPC",
            "ionizable_lipid": "DLin-MC3-DMA",
            "peg_lipid": "DSPE-PEG2000",
            "cholesterol": "Cholesterol",
            "cationic_lipid": "",
            "ph_helper": "",
            "drug": "Doxorubicin",
            "drug_loading_wt_fraction": 0.10,
            "notes": "Baseline LNP: DSPC/MC3/CHOL/PEG + DOX"
        },
        {
            "system_id": "SYSTEM_003",
            "structural_lipid": "DSPC",
            "ionizable_lipid": "DLin-MC3-DMA",
            "peg_lipid": "DSPE-PEG2000",
            "cholesterol": "Cholesterol",
            "cationic_lipid": "",
            "ph_helper": "",
            "drug": "Olaparib",
            "drug_loading_wt_fraction": 0.07,
            "notes": "Baseline LNP: DSPC/MC3/CHOL/PEG + OLA"
        },
        # TNBC-targeted (add cationic lipid)
        {
            "system_id": "SYSTEM_004",
            "structural_lipid": "DSPC",
            "ionizable_lipid": "DLin-MC3-DMA",
            "peg_lipid": "DSPE-PEG2000",
            "cholesterol": "Cholesterol",
            "cationic_lipid": "DOTAP",
            "ph_helper": "",
            "drug": "Paclitaxel",
            "drug_loading_wt_fraction": 0.09,
            "notes": "TNBC-targeted: add DOTAP"
        },
        {
            "system_id": "SYSTEM_005",
            "structural_lipid": "DSPC",
            "ionizable_lipid": "DLin-MC3-DMA",
            "peg_lipid": "DSPE-PEG2000",
            "cholesterol": "Cholesterol",
            "cationic_lipid": "DC-Chol",
            "ph_helper": "",
            "drug": "Doxorubicin",
            "drug_loading_wt_fraction": 0.09,
            "notes": "TNBC-targeted: add DC-Chol"
        },
        # Endosomal escape optimized (add DOPE)
        {
            "system_id": "SYSTEM_006",
            "structural_lipid": "DSPC",
            "ionizable_lipid": "DLin-MC3-DMA",
            "peg_lipid": "DSPE-PEG2000",
            "cholesterol": "Cholesterol",
            "cationic_lipid": "",
            "ph_helper": "DOPE",
            "drug": "Paclitaxel",
            "drug_loading_wt_fraction": 0.08,
            "notes": "Endosomal escape helper (DOPE)"
        },
        {
            "system_id": "SYSTEM_007",
            "structural_lipid": "DSPC",
            "ionizable_lipid": "SM-102",
            "peg_lipid": "DSPE-PEG2000",
            "cholesterol": "Cholesterol",
            "cationic_lipid": "",
            "ph_helper": "DOPE",
            "drug": "Olaparib",
            "drug_loading_wt_fraction": 0.06,
            "notes": "SM-102 + DOPE variant"
        },
        # Variations in structural lipid
        {
            "system_id": "SYSTEM_008",
            "structural_lipid": "DOPC",
            "ionizable_lipid": "DLin-MC3-DMA",
            "peg_lipid": "DSPE-PEG2000",
            "cholesterol": "Cholesterol",
            "cationic_lipid": "",
            "ph_helper": "",
            "drug": "Paclitaxel",
            "drug_loading_wt_fraction": 0.08,
            "notes": "DOPC-based LNP"
        },
        {
            "system_id": "SYSTEM_009",
            "structural_lipid": "POPC",
            "ionizable_lipid": "DLin-MC3-DMA",
            "peg_lipid": "DSPE-PEG2000",
            "cholesterol": "Cholesterol",
            "cationic_lipid": "",
            "ph_helper": "",
            "drug": "Doxorubicin",
            "drug_loading_wt_fraction": 0.09,
            "notes": "POPC-based LNP"
        },
        {
            "system_id": "SYSTEM_010",
            "structural_lipid": "POPC",
            "ionizable_lipid": "SM-102",
            "peg_lipid": "DSPE-PEG2000",
            "cholesterol": "Cholesterol",
            "cationic_lipid": "",
            "ph_helper": "",
            "drug": "Olaparib",
            "drug_loading_wt_fraction": 0.07,
            "notes": "POPC + SM-102 variant"
        },
    ]

    for row in base_self_assembly:
        row["group"] = "self_assembly"
        row["membrane_type"] = "none"

    systems.extend(base_self_assembly)

    # ---- Group B: Membrane interaction (TNBC vs Normal, 8 systems) ----
    # Take a few representative LNPs and pair with TNBC / Normal membranes

    membrane_interaction = []

    # Use some of the self-assembly formulations as base
    base_ids_for_membrane = ["SYSTEM_001", "SYSTEM_004", "SYSTEM_006", "SYSTEM_008"]

    base_lookup = {row["system_id"]: row for row in base_self_assembly}

    idx = 11  # SYSTEM_011 onwards
    for base_id in base_ids_for_membrane:
        base = base_lookup[base_id]

        # TNBC membrane
        membrane_interaction.append({
            "system_id": f"SYSTEM_{idx:03d}",
            "group": "membrane_interaction",
            "membrane_type": "TNBC",
            "structural_lipid": base["structural_lipid"],
            "ionizable_lipid": base["ionizable_lipid"],
            "peg_lipid": base["peg_lipid"],
            "cholesterol": base["cholesterol"],
            "cationic_lipid": base["cationic_lipid"],
            "ph_helper": base["ph_helper"],
            "drug": base["drug"],
            "drug_loading_wt_fraction": base["drug_loading_wt_fraction"],
            "notes": f"Membrane interaction with TNBC membrane, based on {base_id}"
        })
        idx += 1

        # Normal membrane
        membrane_interaction.append({
            "system_id": f"SYSTEM_{idx:03d}",
            "group": "membrane_interaction",
            "membrane_type": "Normal",
            "structural_lipid": base["structural_lipid"],
            "ionizable_lipid": base["ionizable_lipid"],
            "peg_lipid": base["peg_lipid"],
            "cholesterol": base["cholesterol"],
            "cationic_lipid": base["cationic_lipid"],
            "ph_helper": base["ph_helper"],
            "drug": base["drug"],
            "drug_loading_wt_fraction": base["drug_loading_wt_fraction"],
            "notes": f"Membrane interaction with Normal membrane, based on {base_id}"
        })
        idx += 1

    systems.extend(membrane_interaction)

    return systems


def write_formulations(project_root: Path) -> Path:
    systems = define_core_formulations()
    df = pd.DataFrame(systems)

    systems_dir = project_root / "phase_1_md_simulations" / "data" / "systems"
    systems_dir.mkdir(parents=True, exist_ok=True)

    csv_path = systems_dir / "core_formulations.csv"
    df.to_csv(csv_path, index=False)

    # Also create per-system folders with metadata.json
    for row in systems:
        sid = row["system_id"]
        sys_folder = systems_dir / sid.lower()  # e.g., system_001
        sys_folder.mkdir(exist_ok=True)
        metadata_path = sys_folder / "metadata.json"
        with metadata_path.open("w") as f:
            json.dump(row, f, indent=2)

    return csv_path


def main():
    project_root = Path(__file__).resolve().parents[2]
    csv_path = write_formulations(project_root)

    print(f"✅ CORE LNP formulations written to: {csv_path}")
    print("   Per-system metadata.json created in:")
    print("   ", project_root / 'phase_1_md_simulations' / 'data' / 'systems' / 'system_001')
    print("   Total systems:", len(define_core_formulations()))


if __name__ == "__main__":
    main()
