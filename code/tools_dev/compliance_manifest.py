"""Write a review snapshot of the runtime compliance manifest (stichtag/manifest.py, D45) to
code/gold/compliance_manifest.json, for tools_dev/frame_check.py and for reading by hand. The runtime never
reads this file. Run from the repository root:  python code/tools_dev/compliance_manifest.py
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
from stichtag.agent.manifest import all_entries  # noqa: E402

OUT = Path(__file__).resolve().parents[1] / "gold" / "compliance_manifest.json"


def main():
    entries = list(all_entries().values())
    counts = {g: sum(e["group"] == g for e in entries) for g in ("text", "metadata", "vision")}
    OUT.write_text(json.dumps({"groups": counts, "cases": entries}, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(f"{len(entries)} cases -> {OUT.name}: {counts}")


if __name__ == "__main__":
    main()
