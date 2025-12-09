Sat Dec  6 11:25:43 UTC 2025: Phase 1 started – core lipid and drug libraries created.
2025-12-06T11:52:01 – Batch MD start – group=self_assembly, systems=3, steps=10000
2025-12-06T11:52:35 – MD completed – SYSTEM_001, steps=10000
2025-12-06T11:53:08 – MD completed – SYSTEM_002, steps=10000
2025-12-06T11:53:41 – MD completed – SYSTEM_003, steps=10000
Sat Dec  6 11:55:28 UTC 2025: Batch MD test – self_assembly, 3 systems (SYSTEM_001–003), 10000 steps each successful.
2025-12-06T11:56:01 – Summarized core MD benchmarks (3 systems).
2025-12-06T11:56:35 – Batch MD start – group=self_assembly, systems=10, steps=10000
2025-12-06T11:57:08 – MD completed – SYSTEM_001, steps=10000
2025-12-06T11:57:41 – MD completed – SYSTEM_002, steps=10000
2025-12-06T11:58:14 – MD completed – SYSTEM_003, steps=10000
2025-12-06T11:58:47 – MD completed – SYSTEM_004, steps=10000
2025-12-06T11:59:19 – MD completed – SYSTEM_005, steps=10000
2025-12-06T11:59:52 – MD completed – SYSTEM_006, steps=10000
2025-12-06T12:00:25 – MD completed – SYSTEM_007, steps=10000
2025-12-06T12:00:58 – MD completed – SYSTEM_008, steps=10000
2025-12-06T12:01:32 – MD completed – SYSTEM_009, steps=10000
2025-12-06T12:02:05 – MD completed – SYSTEM_010, steps=10000
2025-12-06T12:09:01 – Summarized core MD benchmarks (10 systems).
Sat Dec  6 12:09:17 UTC 2025: MD batch – self_assembly group, SYSTEM_001–010, 10000 steps each completed successfully.
2025-12-06T12:09:36 – Batch MD start – group=membrane_interaction, systems=4, steps=10000
2025-12-06T12:10:09 – MD completed – SYSTEM_011, steps=10000
2025-12-06T12:10:42 – MD completed – SYSTEM_012, steps=10000
2025-12-06T12:11:13 – MD completed – SYSTEM_013, steps=10000
2025-12-06T12:11:46 – MD completed – SYSTEM_014, steps=10000
2025-12-06T12:12:34 – Summarized core MD benchmarks (14 systems).
Sat Dec  6 12:12:41 UTC 2025: MD batch – membrane_interaction group, SYSTEM_011–014, 10000 steps each completed.
2025-12-06T12:12:47 – Batch MD start – group=self_assembly, systems=3, steps=50000
2025-12-06T12:15:33 – MD completed – SYSTEM_001, steps=50000
2025-12-06T12:18:18 – MD completed – SYSTEM_002, steps=50000
2025-12-06T12:21:04 – MD completed – SYSTEM_003, steps=50000
Sat Dec  6 13:18:54 UTC 2025: Core QC pipeline complete – RMSD/Rg + performance aggregated into core_qc_overview.csv for SYSTEM_001–010.
2025-12-06T14:40:39 – Batch MD start – group=self_assembly, systems=10, steps=250000
2025-12-06T14:50:48 – MD completed – SYSTEM_001, steps=250000
2025-12-06T15:00:53 – MD completed – SYSTEM_002, steps=250000
2025-12-06T15:10:49 – MD completed – SYSTEM_003, steps=250000
2025-12-06T15:20:38 – MD completed – SYSTEM_004, steps=250000
2025-12-06T15:30:18 – MD completed – SYSTEM_005, steps=250000
2025-12-06T15:40:00 – MD completed – SYSTEM_006, steps=250000
2025-12-06T15:49:41 – MD completed – SYSTEM_007, steps=250000
2025-12-06T15:59:22 – MD completed – SYSTEM_008, steps=250000
2025-12-06T16:09:01 – MD completed – SYSTEM_009, steps=250000
2025-12-06T16:18:42 – MD completed – SYSTEM_010, steps=250000
Sun Dec  7 03:04:58 UTC 2025: Phase 1 membrane interaction pairs summarized + plots generated (membrane_pairs_delta_rg.png, membrane_pairs_delta_rmsd.png).
Sun Dec  7 03:18:48 UTC 2025: Phase 1 core dataset v1 frozen (18 systems, self-assembly + membrane interaction).
Sun Dec  7 07:24:02 UTC 2025: First real MD system (SYSTEM_REAL_001, TIP3P waterbox) run via run_md_real_system.py – 0.1 ns, trajectory + log + state saved.
Sun Dec  7 07:27:00 UTC 2025: Real MD QC pipeline validated on SYSTEM_REAL_001 (TIP3P waterbox) – RMSD/Rg computed and plots + summary.json saved under results/analysis_qc_real/.
Sun Dec  7 14:11:39 UTC 2025: Real TNBC vs Normal waterbox pair summarized (SYSTEM_REAL_TNBC_001 vs SYSTEM_REAL_NORMAL_001) – phase1_real_membrane_pair_summary.* written.
Sun Dec  7 14:16:25 UTC 2025: Phase 1 REAL MD scaffolding completed – real_core_dataset + real membrane pair tables exported (tables_real/*). Placeholder waterbox systems now wired into full pipeline.
Mon Dec  8 07:54:21 UTC 2025: Generated GAFF2 parameters for Paclitaxel (paclitaxel_gaff2.mol2 + paclitaxel_gaff2.frcmod) and linked in SYSTEM_REAL_LNP_001 metadata.
Mon Dec  8 10:47:05 UTC 2025: Added prototype POPC membrane patches (tnbc_membrane.pdb, normal_membrane.pdb) from VMD examples as placeholders for TNBC/Normal. Will replace with CHARMM-GUI TNBC/Normal compositions later.
Mon Dec  8 12:30:14 UTC 2025: Added SYSTEM_REAL_LNP_001 to REAL core MD/QC dataset (basic+advanced analysis, tables_real updated).
