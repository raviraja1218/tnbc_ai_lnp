"""
Minimal validation suite for Phase 0.
Checks:
- Conda env name
- GPU availability (nvidia-smi)
- OpenMM import
- Core directories exist
"""

import os
import subprocess
from datetime import datetime
from pathlib import Path


class ProjectValidation:
    def __init__(self):
        self.results = []

    def run(self):
        tests = [
            ("Conda env is tnbc_ai_lnp", self.test_conda_env),
            ("GPU command works", self.test_gpu),
            ("OpenMM importable", self.test_openmm_import),
            ("Core project directories exist", self.test_directories),
        ]

        for name, func in tests:
            try:
                ok, msg = func()
                status = "PASS" if ok else "FAIL"
            except Exception as e:
                ok, msg = False, str(e)
                status = "ERROR"

            self.results.append((name, status, msg))
            print(f"{name}: {status} – {msg}")

        self.write_report()

    def test_conda_env(self):
        env_name = os.environ.get("CONDA_DEFAULT_ENV", "")
        return env_name == "tnbc_ai_lnp", f"Active env: {env_name}"

    def test_gpu(self):
        try:
            out = subprocess.check_output(["nvidia-smi"], stderr=subprocess.STDOUT)
            line0 = out.decode().splitlines()[0]
            return True, line0
        except Exception as e:
            return False, str(e)

    def test_openmm_import(self):
        try:
            import openmm  # noqa: F401
            return True, "OpenMM import OK"
        except Exception as e:
            return False, str(e)

    def test_directories(self):
        required = [
            "phase_0_setup",
            "phase_1_md_simulations",
            "phase_2_ml_models",
            "phase_3_generative_design",
            "phase_4_validation",
            "phase_5_manuscript",
            "visualizations",
            "data",
            "docs",
        ]
        missing = [d for d in required if not Path(d).exists()]
        if missing:
            return False, f"Missing: {missing}"
        return True, "All core directories present"

    def write_report(self):
        report_path = Path("phase_0_setup/validation/validation_report.md")
        report_path.parent.mkdir(parents=True, exist_ok=True)

        lines = [
            "# TNBC AI-LNP – Phase 0 Validation Report",
            "",
            f"Generated: {datetime.now().isoformat()}",
            "",
            "## Results",
            "",
        ]
        for name, status, msg in self.results:
            lines.append(f"- **{name}**: {status} – {msg}")

        report_path.write_text("\n".join(lines))
        print("Wrote validation report to", report_path)


if __name__ == "__main__":
    pv = ProjectValidation()
    pv.run()
