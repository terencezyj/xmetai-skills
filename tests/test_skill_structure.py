from __future__ import annotations

import py_compile
from pathlib import Path


ROOT = Path(__file__).resolve().parents[1]
SKILL = ROOT / "skills" / "xmetai-weather-modeling"
DATA_SKILL = ROOT / "skills" / "xmetai-data-processing"


def test_required_skill_files_exist() -> None:
    assert (SKILL / "SKILL.md").exists()
    assert (SKILL / "agents" / "openai.yaml").exists()
    assert (SKILL / "references").is_dir()
    assert (SKILL / "scripts").is_dir()


def test_skill_frontmatter() -> None:
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    assert text.startswith("---\n")
    assert "name: xmetai-weather-modeling" in text
    assert "description:" in text
    assert "Zarr writes" in text


def test_referenced_files_exist() -> None:
    text = (SKILL / "SKILL.md").read_text(encoding="utf-8")
    for rel in [
        "references/zarr-static-contracts.md",
        "references/model-contracts.md",
        "references/inference-export-deploy.md",
        "references/shape-debugging.md",
    ]:
        assert rel in text
        assert (SKILL / rel).exists()


def test_scripts_compile() -> None:
    for skill in (SKILL, DATA_SKILL):
        for script in (skill / "scripts").glob("*.py"):
            py_compile.compile(str(script), doraise=True)


def test_data_processing_first_phase_resources() -> None:
    text = (DATA_SKILL / "SKILL.md").read_text(encoding="utf-8")
    for name in [
        "convert_dataset.py",
        "validate_dataset.py",
        "compare_datasets.py",
        "plan_dataset_operation.py",
        "run_dataset_pipeline.py",
    ]:
        assert name in text
        assert (DATA_SKILL / "scripts" / name).is_file()
