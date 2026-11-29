"""Validate entries and build the reviewed runtime catalog."""

import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT))

from schema import CatalogDocument, CommunityDapp


def build(directory: Path = ROOT / "dapps") -> str:
    entries = []
    for path in sorted(directory.iterdir()):
        if path.is_symlink() or path.suffix != ".json" or not path.is_file():
            raise ValueError(f"Unexpected entry: {path.name}; use regular JSON files")
        entry = CommunityDapp.model_validate_json(path.read_bytes())
        if path.stem != entry.id:
            raise ValueError(f"{path.name}: filename must match id {entry.id}")
        entries.append(entry.model_dump())
    document = CatalogDocument.model_validate({"version": 1, "dapps": entries})
    generated = json.dumps(document.model_dump(), indent=2, ensure_ascii=False) + "\n"
    if len(generated.encode("utf-8")) > 1_000_000:
        raise ValueError("Catalog exceeds the backend's one-megabyte limit")
    return generated


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--check", action="store_true", help="Fail if catalog.json is stale")
    args = parser.parse_args()
    generated = build()
    destination = ROOT / "catalog.json"
    if args.check:
        if not destination.exists() or destination.read_text() != generated:
            raise SystemExit("catalog.json is stale. Run: python scripts/catalog.py")
        print("Catalog validated and up to date")
    else:
        destination.write_text(generated)
        print("Built catalog.json")


if __name__ == "__main__":
    main()
