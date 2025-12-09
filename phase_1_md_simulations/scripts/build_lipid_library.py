#!/usr/bin/env python

"""
TNBC AI-LNP Project
Phase 1 - Week 3, Day 1

Script: build_lipid_library.py
Purpose: Create a CORE lipid database (names + functional categories)
         for use in LNP formulation generation.

This is a *simple, safe* version:
- No RDKit yet
- Just structured metadata in a CSV
- Easy to extend later with real SMILES + computed properties
"""

import os
import pandas as pd
from pathlib import Path


def get_core_lipids():
    """
    Define the CORE lipid set we will use for early Phase 1.

    We group lipids by their functional role in LNPs:
    - structural: backbone lipids for forming the bilayer/core
    - cholesterol: stability and fluidity
    - stealth: PEG-lipids for circulation time
    - ionizable: pH-dependent charge, endosomal escape
    - cationic: positive charge for targeting / complexation
    - pH_sensitive: promotes fusion at low pH
    """
    core_lipids = [
        # Structural lipids
        {"name": "DSPC", "short_name": "DSPC", "category": "structural",
         "notes": "Distearoylphosphatidylcholine, common structural lipid"},
        {"name": "DPPC", "short_name": "DPPC", "category": "structural",
         "notes": "Dipalmitoylphosphatidylcholine, structural lipid"},
        {"name": "DOPC", "short_name": "DOPC", "category": "structural",
         "notes": "Dioleoylphosphatidylcholine, unsaturated structural lipid"},
        {"name": "POPC", "short_name": "POPC", "category": "structural",
         "notes": "Palmitoyl-oleoyl-phosphatidylcholine, common bilayer lipid"},

        # Cholesterol
        {"name": "Cholesterol", "short_name": "CHOL", "category": "cholesterol",
         "notes": "Stabilizes lipid bilayers, controls fluidity"},

        # Stealth (PEGylated lipids)
        {"name": "DSPE-PEG2000", "short_name": "DSPE-PEG2000", "category": "stealth",
         "notes": "PEGylated lipid for long circulation"},
        {"name": "DMPE-PEG2000", "short_name": "DMPE-PEG2000", "category": "stealth",
         "notes": "Alternative PEG-lipid for stealth"},

        # Ionizable lipids (critical for LNPs)
        {"name": "DLin-MC3-DMA", "short_name": "MC3", "category": "ionizable",
         "notes": "Clinically used ionizable lipid (Onpattro LNPs)"},
        {"name": "SM-102", "short_name": "SM-102", "category": "ionizable",
         "notes": "Ionizable lipid used in mRNA vaccines"},
        {"name": "ALC-0315", "short_name": "ALC-0315", "category": "ionizable",
         "notes": "Ionizable lipid used in COVID-19 LNPs"},

        # Cationic lipids for TNBC targeting
        {"name": "DOTAP", "short_name": "DOTAP", "category": "cationic",
         "notes": "Cationic lipid, enhances cell interaction"},
        {"name": "DOTMA", "short_name": "DOTMA", "category": "cationic",
         "notes": "Cationic lipid, transfection agent"},
        {"name": "DC-Chol", "short_name": "DC-CHOL", "category": "cationic",
         "notes": "Cationic cholesterol derivative"},

        # pH-sensitive (endosomal escape helpers)
        {"name": "DOPE", "short_name": "DOPE", "category": "pH_sensitive",
         "notes": "Forms inverted hexagonal phases, helps fusion"},
        {"name": "CHEMS", "short_name": "CHEMS", "category": "pH_sensitive",
         "notes": "Cholesteryl hemisuccinate, pH-sensitive behavior"},

        # A few extras for diversity (placeholders for now)
        {"name": "POPG", "short_name": "POPG", "category": "structural",
         "notes": "Negatively charged phosphatidylglycerol"},
        {"name": "PS_generic", "short_name": "PS", "category": "structural",
         "notes": "Generic phosphatidylserine-like lipid (TNBC exposure)"},
        {"name": "Sphingomyelin_generic", "short_name": "SM", "category": "structural",
         "notes": "Generic sphingomyelin-like lipid"},
        {"name": "HelperLipid_1", "short_name": "HL1", "category": "helper",
         "notes": "Placeholder helper lipid for diversity"},
        {"name": "HelperLipid_2", "short_name": "HL2", "category": "helper",
         "notes": "Placeholder helper lipid for diversity"},
    ]

    return core_lipids


def create_lipid_library_csv(output_path: Path) -> Path:
    """
    Create the core lipid library CSV at the given path.

    Columns:
    - name: full name
    - short_name: abbreviation used in system IDs
    - category: functional category
    - notes: short description
    """
    lipids = get_core_lipids()
    df = pd.DataFrame(lipids)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)

    return output_path


def main():
    project_root = Path(__file__).resolve().parents[2]  # go up from scripts/ to project root
    output_dir = project_root / "phase_1_md_simulations" / "data" / "lipid_library"
    output_csv = output_dir / "core_lipid_properties.csv"

    created_path = create_lipid_library_csv(output_csv)
    print(f"✅ CORE lipid library created: {created_path}")
    print(f"   Number of lipids: {len(get_core_lipids())}")
    print("   You can open it with:  cat", created_path)


if __name__ == "__main__":
    main()
