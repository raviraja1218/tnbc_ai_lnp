# Phase 1 – Real MD Status & TODO

## ✅ Completed

- Toy-world Phase 1 complete:
  - 18 systems (10 self_assembly, 8 membrane_interaction)
  - QC + aggregation + tables + membrane pair analysis
  - phase1_core_dataset.csv + v1 snapshot

- Real MD branch:
  - SYSTEM_REAL_001 (TIP3P water box) defined under data/real_systems/
  - Real MD runner: scripts/real_md/run_md_real_system.py
  - Runs up to 0.5 ns successfully
  - Real QC + plots + summary:
    - results/analysis_qc_real/SYSTEM_REAL_001/
  - Quick summary:
    - results/phase1_real_quick_summary.txt

## 🔴 Remaining for Nature-ready Phase 1

1. Real LNP coordinates (DSPC/MC3/Chol/PEG + PTX) for SYSTEM_REAL_001
2. Real TNBC and Normal membrane PDBs
3. Real LNP–membrane interaction MD
4. PMF (Paclitaxel across TNBC vs Normal membranes)
5. Endosomal escape (pH-dependent MC3 state simulations)
6. Advanced descriptors + lnp_dataset_cleaned.csv
7. Validation vs literature + Extended Data Fig 1
8. Final Figure 2 assembly (A–D) using real MD, PMF, and pH simulations

