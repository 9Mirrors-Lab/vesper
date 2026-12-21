#!/usr/bin/env python3
"""Strip Colab execution outputs & broken ipywidgets metadata while preserving L4 GPU settings."""

import json
import pathlib
import sys


def clean_notebook(path: pathlib.Path) -> bool:
    raw = path.read_text(encoding="utf-8")
    nb = json.loads(raw)

    colab_meta = nb.get("metadata", {}).get("colab", {})
    nb["metadata"] = {
        "accelerator": "GPU",
        "colab": {
            "name": colab_meta.get("name") or path.name,
            "provenance": [],
            "machine_shape": "hm",
            "gpuType": "L4",
            "include_colab_link": True,
        },
        "kernelspec": {
            "display_name": "Python 3",
            "name": "python3",
        },
    }

    for cell in nb.get("cells", []):
        if cell.get("cell_type") == "code":
            cell["outputs"] = []
            cell["execution_count"] = None
        cell_meta = cell.get("metadata", {})
        for noisy_key in ("colab", "outputId", "executionInfo"):
            cell_meta.pop(noisy_key, None)

    cleaned = json.dumps(nb, indent=2) + "\n"
    if cleaned != raw:
        path.write_text(cleaned, encoding="utf-8")
        return True
    return False


def main() -> int:
    repo_root = pathlib.Path(__file__).resolve().parent.parent
    changed = []
    for nb_path in sorted(repo_root.glob("*.ipynb")):
        if clean_notebook(nb_path):
            changed.append(nb_path.name)

    if changed:
        print(f"Cleaned notebook(s): {', '.join(changed)}")
    else:
        print("All notebooks are already clean.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
