"""Build the self-contained submission notebook from notebooks/notebook_template.py.

1. Every line `# INLINE: <module>` in the template is replaced by the source code of
   src/pm25/<module>.py (without its `from pm25...` imports), so the .ipynb shows all the
   code and does not depend on the src/ folder.
2. jupytext turns the percent-format script into an .ipynb.
3. With --execute the notebook is run top to bottom (like "Restart & Run All"), the run time is
   printed, and the outputs are saved into the file.

Usage (from the project root):  python scripts/build_notebook.py [--execute]
The group name comes from the GROUP_NAME environment variable (default "GroupName").
"""
import os
import re
import sys
import time
from pathlib import Path

import jupytext
import nbformat
from nbconvert.preprocessors import CellExecutionError, ExecutePreprocessor

ROOT = Path(__file__).resolve().parent.parent
TEMPLATE = ROOT / "notebooks" / "notebook_template.py"
GROUP = os.environ.get("GROUP_NAME", "GroupName")
OUT_PY = ROOT / "notebooks" / f"SDS311_Project_{GROUP}.py"
OUT_NB = ROOT / "notebooks" / f"SDS311_Project_{GROUP}.ipynb"


def module_source(name: str) -> str:
    """Source of src/pm25/<name>.py without the project-internal imports."""
    text = (ROOT / "src" / "pm25" / f"{name}.py").read_text()
    kept = [ln for ln in text.splitlines() if not re.match(r"\s*(from pm25\.|import pm25)", ln)]
    return "\n".join(kept).strip("\n")


def expand(template: str) -> str:
    return re.sub(
        r"^# INLINE: (\w+)\s*$",
        lambda m: module_source(m.group(1)),
        template.replace("{GROUP}", GROUP),
        flags=re.M,
    )


def main() -> int:
    OUT_PY.write_text(expand(TEMPLATE.read_text()))
    nb = jupytext.read(OUT_PY)
    if "--execute" in sys.argv:
        start = time.time()
        ep = ExecutePreprocessor(timeout=1800, kernel_name="python3")
        try:
            ep.preprocess(nb, {"metadata": {"path": str(ROOT / "notebooks")}})
        except CellExecutionError as err:
            nbformat.write(nb, OUT_NB)
            print(err)
            return 1
        print(f"notebook executed in {time.time() - start:.1f} s")
    nbformat.write(nb, OUT_NB)
    print("wrote", OUT_NB)
    return 0


if __name__ == "__main__":
    sys.exit(main())
