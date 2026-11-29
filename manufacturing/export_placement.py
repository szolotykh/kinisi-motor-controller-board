"""Export the SMD CPL, applying persistent rotation and position offset fields.

Run: python manufacturing/export_placement.py [--kicad-cli PATH]
Uses a fresh KiCad export on every run, so offsets are never accumulated.
"""

import argparse
import csv
import math
import os
from pathlib import Path
import re
import shutil
import subprocess
import tempfile


ROOT = Path(__file__).resolve().parents[1]
FIELD = "FT Rotation Offset"
POSITION_FIELD = "FT Position Offset"


def blocks(text):
    """Yield direct children of a KiCad S-expression without changing it."""
    depth, quoted, escaped, start = 0, False, False, 0
    for index, char in enumerate(text):
        if quoted:
            if escaped:
                escaped = False
            elif char == "\\":
                escaped = True
            elif char == '"':
                quoted = False
        elif char == '"':
            quoted = True
        elif char == "(":
            if depth == 1:
                start = index
            depth += 1
        elif char == ")":
            depth -= 1
            if depth < 0:
                raise ValueError("Unbalanced KiCad S-expression")
            if depth == 1:
                yield text[start:index + 1]
    if depth or quoted:
        raise ValueError("Incomplete KiCad S-expression")


def footprint_fields(board):
    result = {}
    for block in blocks(board):
        if not block.startswith("(footprint "):
            continue
        fields = {}
        for child in blocks(block):
            match = re.match(r'\(property "([^"\n]+)" "([^"\n]*)"', child)
            if match:
                fields[match[1]] = match[2]
        ref = fields["Reference"]
        if ref in result:
            raise ValueError(f"Duplicate reference: {ref}")
        result[ref] = fields
    return result


def find_cli(explicit):
    if explicit:
        return explicit
    found = shutil.which("kicad-cli")
    if found:
        return found
    # Prefer the per-user KiCad 10 installation over older system versions.
    for base in (Path(os.environ.get("LOCALAPPDATA", "")) / "Programs",
                 Path(os.environ.get("PROGRAMFILES", "C:/Program Files"))):
        for version in ("10.0", "9.0"):
            candidate = base / "KiCad" / version / "bin/kicad-cli.exe"
            if candidate.is_file():
                return str(candidate)
    raise RuntimeError("KiCad CLI not found; pass --kicad-cli PATH")


def placement_values(row, fields):
    """Return X, Y and angle using offsets relative to the raw footprint anchor."""
    ref = row["Ref"]
    if fields.get("FT Origin", "Anchor") != "Anchor":
        raise ValueError(f"{ref}: this exporter supports only FT Origin=Anchor")
    offset = float(fields.get(FIELD, "0"))
    if not math.isfinite(offset):
        raise ValueError(f"{ref}: invalid {FIELD}")
    try:
        local_x, local_y = map(float, fields.get(POSITION_FIELD, "0,0").split(","))
    except ValueError as error:
        raise ValueError(f"{ref}: {POSITION_FIELD} must contain two comma-separated millimetre values") from error
    if not all(math.isfinite(value) for value in (local_x, local_y)):
        raise ValueError(f"{ref}: invalid {POSITION_FIELD}")
    if (offset or local_x or local_y) and row["Side"].lower() != "top":
        raise ValueError(f"{ref}: bottom-side correction needs a placement review")
    raw_angle = float(row["Rot"])
    angle = raw_angle
    # Preserve uncorrected rows; normalize corrected rows for JLCPCB.
    if offset:
        angle = (angle + offset) % 360
        print(f"{ref}: {row['Rot']} + ({offset:g}) -> {angle:g} degrees")
    x, y = row["PosX"], row["PosY"]
    if local_x or local_y:
        # FT offsets use footprint-local axes, X right and Y up at zero angle.
        # Transform with the raw PCB angle, not the assembly rotation correction.
        radians = math.radians(raw_angle)
        dx = local_x * math.cos(radians) - local_y * math.sin(radians)
        dy = local_x * math.sin(radians) + local_y * math.cos(radians)
        x = f"{float(x) + dx:.6f}"
        y = f"{float(y) + dy:.6f}"
        print(f"{ref}: CPL position ({row['PosX']}, {row['PosY']}) -> ({x}, {y}) mm")
    return x, y, f"{angle:.6f}"


def build_placements(rows, metadata, bom_refs):
    """Validate a fresh KiCad export and apply the saved assembly offsets."""
    refs = [row["Ref"] for row in rows]
    if len(refs) != len(set(refs)) or set(refs) != set(bom_refs):
        raise ValueError("SMD export and BOM references differ; refresh the BOM before exporting")
    result = []
    for row in rows:
        ref = row["Ref"]
        fields = metadata[ref]
        if fields.get("LCSC Part #") != bom_refs[ref]:
            raise ValueError(f"{ref}: PCB/BOM part numbers differ")
        x, y, angle = placement_values(row, fields)
        result.append([ref, row["Val"], row["Package"], x,
                       y, angle, row["Side"].lower()])
    return result


def export(cli, output):
    board = ROOT / "smart_motor_controller.kicad_pcb"
    metadata = footprint_fields(board.read_text(encoding="utf-8"))
    bom_refs = {}
    with (ROOT / "manufacturing/smart_motor_controller-BOM.csv").open(newline="", encoding="utf-8-sig") as handle:
        for row in csv.DictReader(handle):
            for ref in row["Designator"].split(","):
                if ref in bom_refs:
                    raise ValueError(f"Duplicate BOM reference: {ref}")
                bom_refs[ref] = row["LCSC"]
    with tempfile.TemporaryDirectory(prefix="kinisi-pos-") as temporary:
        raw = Path(temporary) / "raw.csv"
        subprocess.run([cli, "pcb", "export", "pos", "--format", "csv",
                        "--units", "mm", "--side", "both", "--smd-only",
                        "--exclude-dnp", "--use-drill-file-origin",
                        "--output", str(raw), str(board)], check=True)
        with raw.open(newline="", encoding="utf-8-sig") as handle:
            rows = list(csv.DictReader(handle))
    result = build_placements(rows, metadata, bom_refs)
    # Replace only after all checks succeed; never leave a partially written CPL.
    output.parent.mkdir(parents=True, exist_ok=True)
    with tempfile.NamedTemporaryFile(mode="w", newline="", encoding="utf-8",
                                     dir=output.parent, delete=False) as handle:
        staged = Path(handle.name)
        writer = csv.writer(handle, quoting=csv.QUOTE_ALL)
        writer.writerow(["Designator", "Value", "Footprint", "Mid X", "Mid Y", "Rotation", "Layer"])
        writer.writerows(result)
    try:
        staged.replace(output)
    finally:
        staged.unlink(missing_ok=True)
    print(f"Wrote {len(result)} SMD placements to {output}")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kicad-cli")
    parser.add_argument("--output", type=Path,
                        default=ROOT / "manufacturing/smart_motor_controller-SMD-pos.csv")
    args = parser.parse_args()
    export(find_cli(args.kicad_cli), args.output.resolve())
