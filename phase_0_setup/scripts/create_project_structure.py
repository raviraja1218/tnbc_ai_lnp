"""
Create full project directory structure for TNBC AI-LNP project.
"""

import os
from pathlib import Path

PROJECT_STRUCTURE = {
    "phase_0_setup": [
        "environment/",
        "hardware_validation/",
        "vscode_config/",
        "literature_review/",
        "data_sources/",
        "templates/",
        "scripts/initial_tests/",
        "project_management/",
        "validation/",
    ],
    "phase_1_md_simulations": [
        "data/trajectories/",
        "data/analysis/",
        "data/systems/",
        "scripts/simulation/",
        "scripts/analysis/",
        "scripts/visualization/",
        "results/raw/",
        "results/processed/",
        "validation/",
    ],
    "phase_2_ml_models": [
        "data/raw/",
        "data/processed/",
        "data/splits/",
        "models/saved/",
        "models/checkpoints/",
        "training/logs/",
        "evaluation/plots/",
        "evaluation/metrics/",
        "feature_analysis/",
    ],
    "phase_3_generative_design": [
        "data/generated/",
        "data/top_designs/",
        "models/generative/",
        "optimization/",
        "screening/",
        "validation/insilico/",
    ],
    "phase_4_validation": [
        "insilico/",
        "experimental/",
        "data/preliminary/",
        "analysis/statistical/",
        "collaboration/meetings/",
        "validation/comparison/",
    ],
    "phase_5_manuscript": [
        "writing/drafts/",
        "writing/feedback/",
        "figures/raw_plots/",
        "figures/edited_panels/",
        "figures/final/",
        "tables/",
        "supplementary/",
        "submission/",
        "reproducibility/",
    ],
    "visualizations": [
        "phase_1/",
        "phase_2/",
        "phase_3/",
        "phase_4/",
        "templates/",
        "nature_style/",
        "themes/",
    ],
    "data": [
        "literature/",
        "external_databases/",
        "intermediate/",
        "final/",
        "backup/",
    ],
    "docs": [
        "meeting_notes/",
        "presentations/",
        "protocols/",
        "reports/",
        "reviewer_feedback/",
    ],
}


def ensure_readme(path: Path):
    """Create a README.md if it doesn't exist."""
    readme_path = path / "README.md"
    if not readme_path.exists():
        readme_path.write_text(f"# {path.name}\n\nDescribe contents of this directory.\n")


def main():
    root = Path(".").resolve()
    for main_dir, subdirs in PROJECT_STRUCTURE.items():
        for sub in subdirs:
            full_path = root / main_dir / sub
            full_path.mkdir(parents=True, exist_ok=True)

    # Add README to top-level dirs
    for main_dir in PROJECT_STRUCTURE.keys():
        ensure_readme(root / main_dir)

    print("Project structure created.")


if __name__ == "__main__":
    main()
