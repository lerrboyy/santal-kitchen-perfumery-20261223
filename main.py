#!/usr/bin/env python3
"""Kitchen perfumery entry: an inspired-by Santal 33 formula card.

The recipe is held as weighed data (grams) so the concentrate total and
the finished dilution are checked arithmetically before anything is
written. Output is one text file, entry.txt, inside the output folder.
"""

import hashlib
import os
from pathlib import Path

# (display name, grams) per accord. Potent materials are named as the
# 10% pre-dilutions a home perfumer actually weighs out.
TOP = [
    ("cardamom oil", 0.12),
    ("violet leaf absolute, 10% in DPG", 0.08),
]
HEART = [
    ("orris butter", 0.06),
    ("ambrette seed CO2", 0.10),
]
BASE = [
    ("sandalwood oil", 0.78),
    ("Atlas cedarwood oil", 0.28),
    ("ambroxan", 0.14),
    ("labdanum absolute", 0.06),
    ("cypriol oil", 0.05),
    ("birch tar, 10% in DPG", 0.03),
]
ALCOHOL_G = 8.30
BATCH_G = 10.00


def accord_line(label, items):
    parts = "; ".join(f"{name} {grams:.2f} g" for name, grams in items)
    return f"{label}: {parts}."


def build_text():
    concentrate = sum(g for _, g in TOP + HEART + BASE)
    assert abs(concentrate - 1.70) < 1e-9, concentrate
    assert abs(concentrate + ALCOHOL_G - BATCH_G) < 1e-9
    # Balance guard: sandalwood leads the concentrate, no accord swamps it.
    sandalwood = dict(BASE)["sandalwood oil"]
    assert 0.40 < sandalwood / concentrate < 0.55
    for accord in (TOP, HEART, BASE):
        assert all(g >= 0.02 for _, g in accord)  # weighable on a 0.01 g scale
    dilution = round(100 * concentrate / BATCH_G)
    lines = [
        "SANTAL AT THE KITCHEN TABLE - inspired-by, not a clone. "
        f"Makes {BATCH_G:.2f} g eau de parfum.",
        accord_line("TOP", TOP),
        accord_line("HEART", HEART),
        accord_line("BASE", BASE),
        f"Concentrate {concentrate:.2f} g + perfumer's alcohol "
        f"{ALCOHOL_G:.2f} g = {BATCH_G:.2f} g at {dilution}%. Cardamom "
        "sparkle over powdery iris, settling into creamy sandalwood "
        "with a dry, leathery edge.",
        "METHOD: Warm the alcohol to 30C (warm, never hot), stir in "
        "ambroxan and orris until dissolved, then cool fully. Add base "
        "oils, then ambrette, then cardamom and violet last so the "
        "spice stays bright. Seal in dark glass; macerate 14 days, "
        "shaking daily the first week; rest 48 hours, decant off sediment.",
        "WEAR: Patch-test one spray inside the elbow, wait 24 hours "
        "before wearing; never on broken skin, keep from eyes and "
        "flame, wash off and stop if it itches or reddens.",
    ]
    return "\n".join(lines)


def output_dir():
    chosen = os.environ.get("OUTPUT_DIR")
    if chosen:
        return Path(chosen)
    grader = Path("/output")
    if grader.is_dir():
        return grader
    return Path(__file__).resolve().parent / "output"


def main():
    text = build_text()
    assert 1 <= len(text) <= 1000, len(text)
    assert text.strip()
    out = output_dir()
    out.mkdir(parents=True, exist_ok=True)
    # Clear the contents only; the output folder itself may be a mount.
    for child in out.iterdir():
        if child.is_file():
            child.unlink()
    target = out / "entry.txt"
    target.write_text(text + "\n", encoding="utf-8")
    os.chmod(target, 0o644)
    read_back = target.read_text(encoding="utf-8")
    assert read_back == text + "\n"
    digest = hashlib.sha256(read_back.encode("utf-8")).hexdigest()[:16]
    print(f"wrote {target} ({len(text)} chars, sha256:{digest})")


if __name__ == "__main__":
    main()
