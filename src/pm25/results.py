"""results.json: the single source of truth for key numbers (notebook writes, site/slides/video read)."""
import json
from pathlib import Path


def load_results(path: Path) -> dict:
    """Read results.json; an empty dict if it does not exist yet."""
    path = Path(path)
    return json.loads(path.read_text()) if path.exists() else {}


def update_results(path: Path, section: str, values: dict) -> None:
    """Merge `values` into one section of results.json, leaving all other sections untouched."""
    path = Path(path)
    data = load_results(path)
    data.setdefault(section, {}).update(values)
    path.write_text(json.dumps(data, indent=2, ensure_ascii=False, sort_keys=True, default=float))
