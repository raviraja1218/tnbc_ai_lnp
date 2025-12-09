#!/usr/bin/env python

"""
TNBC AI-LNP Project
Phase 1 - Week 3

Script: build_core_drugs.py
Purpose: Create a CORE TNBC drug database (names + basic metadata)
         for initial MD and later ML labeling.

This version uses simple metadata only.
We can extend later with RDKit properties.
"""

import os
import pandas as pd
from pathlib import Path


def get_core_drugs():
    """
    Define the core TNBC-relevant drugs we will focus on initially.
    """
    core_drugs = [
        {
            "name": "Paclitaxel",
            "short_name": "PTX",
            "class": "Chemotherapy",
            "mechanism": "Microtubule stabilizer",
            "tnbc_relevance": "Standard chemotherapy for TNBC",
            "notes": "Hydrophobic, often loaded in LNPs or micelles"
        },
        {
            "name": "Doxorubicin",
            "short_name": "DOX",
            "class": "Anthracycline",
            "mechanism": "Topoisomerase II inhibitor, DNA intercalation",
            "tnbc_relevance": "Commonly used in TNBC regimens",
            "notes": "Fluorescent, useful for imaging uptake"
        },
        {
            "name": "Olaparib",
            "short_name": "OLA",
            "class": "Targeted therapy",
            "mechanism": "PARP inhibitor",
            "tnbc_relevance": "Effective in BRCA-mutated TNBC",
            "notes": "Model targeted small molecule for TNBC"
        },
        # We can add Gemcitabine + siRNA later once pipeline is running
    ]
    return core_drugs


def create_drug_library_csv(output_path: Path) -> Path:
    """
    Create the core drug library CSV at the given path.
    Columns:
    - name, short_name, class, mechanism, tnbc_relevance, notes
    """
    drugs = get_core_drugs()
    df = pd.DataFrame(drugs)

    output_path.parent.mkdir(parents=True, exist_ok=True)
    df.to_csv(output_path, index=False)

    return output_path


def main():
    project_root = Path(__file__).resolve().parents[2]  # go up from scripts/ to project root
    output_dir = project_root / "phase_1_md_simulations" / "data" / "drugs"
    output_csv = output_dir / "core_drugs.csv"

    created_path = create_drug_library_csv(output_csv)
    print(f"✅ CORE drug library created: {created_path}")
    print(f"   Number of drugs: {len(get_core_drugs())}")
    print("   You can open it with:  cat", created_path)


if __name__ == "__main__":
    main()
