"""Acquire the official FatturaPA 1.2.3 XSD into a local runtime cache."""

import hashlib
import shutil
import sys
import urllib.request
from pathlib import Path

DOWNLOADS = {
    "FPA12": (
        "https://www.fatturapa.gov.it/export/documenti/fatturapa/v1.4/"
        "Schema_VFPA12_V1.2.3.xsd"
    ),
    "FPR12": (
        "https://www.fatturapa.gov.it/export/documenti/fatturapa/v1.4/"
        "Schema_VFPR12_v1.2.3.xsd"
    ),
}
PINNED_SHA256 = "152944F6EEF9F5D69EF6E955EE173B32142B00A8C1C5222FC97DFAB5910E8A8C"


def main() -> int:
    destination = Path.home() / ".invoxa" / "artifacts" / "fatturapa" / "1.2.3"
    destination.mkdir(parents=True, exist_ok=True)
    print(
        "FatturaPA XSD redistribution terms are not cleared for INVOXA bundling. "
        "This command performs local-only acquisition for runtime use."
    )
    for profile, url in DOWNLOADS.items():
        target = destination / f"Schema_V{profile}_V1.2.3.xsd"
        with urllib.request.urlopen(url, timeout=60) as response:
            with target.open("wb") as handle:
                shutil.copyfileobj(response, handle)
        checksum = hashlib.sha256(target.read_bytes()).hexdigest().upper()
        if checksum != PINNED_SHA256:
            target.unlink(missing_ok=True)
            print(
                f"Checksum mismatch for {profile}: expected {PINNED_SHA256}, "
                f"got {checksum}",
                file=sys.stderr,
            )
            return 1
        print(f"{profile}: {target}")
    print(
        "Set INVOXA_FATTURAPA_FPA12_XSD and "
        "INVOXA_FATTURAPA_FPR12_XSD to the downloaded paths."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
