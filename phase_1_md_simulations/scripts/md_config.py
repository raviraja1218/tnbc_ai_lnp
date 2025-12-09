#!/usr/bin/env python

"""
TNBC AI-LNP Project
Phase 1 - MD Config

Central place to define:
- Project root
- Results directories
- OpenMM platform selection (CPU for now)
"""

from pathlib import Path
import openmm as mm


def get_project_root() -> Path:
    """Return the project root (tnbc_ai_lnp)."""
    return Path(__file__).resolve().parents[2]


def get_results_dir() -> Path:
    """Return the root results directory for Phase 1."""
    root = get_project_root()
    results_dir = root / "phase_1_md_simulations" / "results"
    results_dir.mkdir(parents=True, exist_ok=True)
    return results_dir


def get_cpu_platform():
    """
    Return CPU platform for OpenMM.

    We explicitly avoid CUDA here because of:
        CUDA_ERROR_UNSUPPORTED_PTX_VERSION
    When CUDA is fixed, we can add a get_cuda_platform() later.
    """
    platform = mm.Platform.getPlatformByName("CPU")
    return platform
