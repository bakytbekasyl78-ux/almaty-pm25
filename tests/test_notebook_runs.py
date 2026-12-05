"""Slow end-to-end test: the notebook must build and pass 'Restart & Run All' without errors."""
import json
import os
import subprocess
import sys
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent
GROUP = os.environ.get("GROUP_NAME", "GroupName")
NB = ROOT / "notebooks" / f"SDS311_Project_{GROUP}.ipynb"


@pytest.fixture(scope="module")
def executed_notebook():
    proc = subprocess.run(
        [sys.executable, str(ROOT / "scripts" / "build_notebook.py"), "--execute"],
        cwd=ROOT, capture_output=True, text=True,
    )
    assert proc.returncode == 0, proc.stdout[-2000:] + proc.stderr[-2000:]
    return json.loads(NB.read_text())


@pytest.mark.slow
def test_notebook_executes_cleanly(executed_notebook):
    errors = [
        o for c in executed_notebook["cells"] if c["cell_type"] == "code"
        for o in c.get("outputs", []) if o.get("output_type") == "error"
    ]
    assert not errors


@pytest.mark.slow
def test_notebook_has_required_sections(executed_notebook):
    text = " ".join("".join(c["source"]) for c in executed_notebook["cells"] if c["cell_type"] == "markdown")
    for heading in ["Research questions", "Data description", "Cleaning"]:
        assert heading in text


@pytest.mark.slow
def test_notebook_has_no_absolute_paths_and_no_src_imports(executed_notebook):
    code = "\n".join("".join(c["source"]) for c in executed_notebook["cells"] if c["cell_type"] == "code")
    assert "/Users/" not in code
    assert "from pm25" not in code and "import pm25" not in code  # self-contained notebook
