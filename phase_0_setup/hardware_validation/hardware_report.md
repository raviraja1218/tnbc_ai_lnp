# Hardware Validation Report – TNBC AI-LNP

**Date:** 2025-12-05  
**Machine:** ASUS TUF (RTX 4050, 16 GB RAM, WSL2 Ubuntu)

## GPU & Driver

- Command: `nvidia-smi`
- GPU: NVIDIA GeForce RTX 4050 Laptop GPU
- VRAM: 6141 MiB
- Driver Version: 566.26
- CUDA Version (driver): 12.7

Full output saved in `gpu_specs.txt`.

## OpenMM Validation

- OpenMM version: 8.4
- Platforms detected:
  - 0: Reference
  - 1: CPU
  - 2: CUDA
- `openmm.testInstallation()` completed and output is saved in `openmm_test_results.txt`.

## MD Benchmark

Script: `benchmark_md.py` (dummy 2000-particle system, 5000 steps, 2 fs timestep)

- CUDA attempt:
  - Platform selected: CUDA
  - Result: **Failed**
  - Error: `CUDA_ERROR_UNSUPPORTED_PTX_VERSION (222)`
  - Interpretation: OpenMM CUDA binaries are not compatible with current driver / CUDA (12.7).

- CPU fallback:
  - Platform: CPU
  - Simulated time: **0.010 ns**
  - Wall time: **12.53 s**
  - Performance: **~69 ns/day** on CPU

## Conclusion

- ✅ OpenMM is correctly installed and functional on the **CPU** platform.
- ⚠️ CUDA platform is detected but not usable due to `CUDA_ERROR_UNSUPPORTED_PTX_VERSION`. GPU acceleration will require:
  - either a different OpenMM build, or
  - adjusting system CUDA/driver configuration.
- For now, **Phase 1–3 will begin using CPU MD**, possibly with:
  - shorter simulations,
  - fewer particles per test system,
  - careful optimization of analysis.

This satisfies Phase 0 requirement: *“Validate your RTX GPU and document capabilities & limitations before starting scientific runs.”*
