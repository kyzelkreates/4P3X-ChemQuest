"""4P3X AI™ · Kyzel Kreates™ · MIT. Verify or refresh offline content hashes."""

import argparse
import base64
import hashlib
import re
from pathlib import Path


def verify(page, update=False):
    source = page.read_text(encoding="utf-8")
    updated = source
    for tag in ("script", "style"):
        blocks = re.findall(rf"<{tag}>(.*?)</{tag}>", source, re.S)
        if len(blocks) != 1:
            raise ValueError(f"Expected one {tag} block")
        checksum = base64.b64encode(
            hashlib.sha256(blocks[0].encode()).digest()
        ).decode()
        updated, count = re.subn(
            rf"{tag}-src '[^']+'", f"{tag}-src 'sha256-{checksum}'", updated
        )
        if count != 1:
            raise ValueError(f"Missing or duplicate {tag} policy")
    if updated != source:
        if not update:
            raise SystemExit(
                "Page changed. Review the edit, then run python integrity.py --update"
            )
        page.write_text(updated, encoding="utf-8")
    print("Script and stylesheet hashes verified.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--update", action="store_true")
    verify(Path(__file__).with_name("index.html"), parser.parse_args().update)
