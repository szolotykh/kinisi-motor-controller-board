"""Generate the current KiCad design's fabrication files and SMD assembly data.

Run from the repository: python manufacturing/generate.py
Requires Python 3.10+ and KiCad CLI 10+. No third-party Python packages.
"""

import argparse
import csv
from datetime import datetime
import hashlib
import json
from pathlib import Path
import re
import shutil
import subprocess
import sys
import tempfile
import xml.etree.ElementTree as ET
import zipfile

from export_placement import ROOT, build_placements, find_cli, footprint_fields


PROJECT = "smart_motor_controller"
LAYERS = (
    "F.Cu", "In1.Cu", "In2.Cu", "B.Cu", "F.Paste", "B.Paste",
    "F.Silkscreen", "B.Silkscreen", "F.Mask", "B.Mask", "Edge.Cuts",
)
BOM_HEADER = ["Comment", "Designator", "Footprint", "LCSC"]
POS_HEADER = ["Designator", "Value", "Footprint", "Mid X", "Mid Y", "Rotation", "Layer"]


def digest(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def source_hashes(root):
    paths = set(root.glob("*.kicad_sch"))
    for suffix in (".kicad_pcb", ".kicad_pro", ".kicad_dru"):
        path = root / (PROJECT + suffix)
        if path.is_file():
            paths.add(path)
    return {p.name: digest(p) for p in sorted(paths)}


def run_cli(cli, *args):
    result = subprocess.run([cli, *map(str, args)], cwd=ROOT,
                            capture_output=True, text=True, encoding="utf-8",
                            errors="replace")
    if result.returncode:
        message = (result.stdout + "\n" + result.stderr).strip()
        raise RuntimeError(f"KiCad {' '.join(map(str, args[:3]))} failed:\n{message}")
    return result.stdout.strip()


def run_checks(cli, board, schematic, stage):
    reports = {}
    commands = {
        "drc": ("pcb", "drc", "--schematic-parity", board),
        "erc": ("sch", "erc", schematic),
    }
    for kind, command in commands.items():
        report = stage / (kind + ".json")
        try:
            run_cli(cli, *command[:-1], "--format", "json", "--exit-code-violations",
                    "--output", report, command[-1])
        except RuntimeError:
            if report.exists():
                data = json.loads(report.read_text(encoding="utf-8"))
                groups = [data] + data.get("sheets", [])
                for group in groups:
                    for key in ("violations", "unconnected_items", "schematic_parity"):
                        for issue in group.get(key, [])[:10]:
                            print(f"  {kind.upper()}: {issue.get('description', issue)}", file=sys.stderr)
            raise
        data = json.loads(report.read_text(encoding="utf-8"))
        groups = [data] + data.get("sheets", [])
        count = sum(len(group.get(key, [])) for group in groups
                    for key in ("violations", "unconnected_items", "schematic_parity"))
        if count:
            raise ValueError(f"{kind.upper()} report contains {count} issues")
        reports[kind] = {"reported_issues": count,
                         "ignored_checks": data.get("ignored_checks", [])}
        print(f"{kind.upper()}: passed; {len(data.get('ignored_checks', []))} configured checks ignored")
    return reports


def footprint_name(name, ref):
    name = name.split(":")[-1]
    return name[len(ref) + 1:] if name.startswith(ref + "_") else name


def natural_ref(ref):
    return tuple(int(p) if p.isdigit() else p for p in re.split(r"(\d+)", ref))


def build_bom(netlist, raw_positions, metadata):
    """Use fresh schematic data, restricted to KiCad's fitted SMD position list."""
    components = {}
    for comp in ET.parse(netlist).getroot().findall("./components/comp"):
        ref = comp.get("ref")
        if ref in components:
            raise ValueError(f"Duplicate schematic reference: {ref}")
        components[ref] = comp
    groups, bom_refs = {}, {}
    for row in raw_positions:
        ref = row["Ref"]
        if ref in bom_refs:
            raise ValueError(f"Duplicate SMD position reference: {ref}")
        if ref not in components or ref not in metadata:
            raise ValueError(f"{ref}: missing from schematic or PCB")
        comp = components[ref]
        fields = {f.get("name"): f.text or "" for f in comp.findall("./fields/field")}
        if any(p.get("name") == "exclude_from_bom" for p in comp.findall("property")):
            raise ValueError(f"{ref}: excluded from BOM but present in placement export")
        part = fields.get("LCSC Part #", "")
        if not re.fullmatch(r"C\d+", part):
            raise ValueError(f"{ref}: missing or invalid schematic LCSC Part #")
        if part != metadata[ref].get("LCSC Part #"):
            raise ValueError(f"{ref}: schematic/PCB part numbers differ; synchronize in KiCad")
        value = comp.findtext("value", "")
        footprint = footprint_name(comp.findtext("footprint", ""), ref)
        if value != row["Val"] or footprint != footprint_name(row["Package"], ref):
            raise ValueError(f"{ref}: schematic/PCB value or footprint differs")
        for field, default in (("FT Rotation Offset", "0"),
                               ("FT Position Offset", "0,0"), ("FT Origin", "Anchor")):
            if fields.get(field, default) != metadata[ref].get(field, default):
                raise ValueError(f"{ref}: schematic/PCB {field} differs")
        groups.setdefault((value, footprint, part), []).append(ref)
        bom_refs[ref] = part
    if not bom_refs:
        raise ValueError("No fitted SMD components found")
    ordered = sorted(groups.items(), key=lambda item: tuple(value.casefold() for value in item[0]))
    rows = [[value, ",".join(sorted(refs, key=natural_ref)), footprint, part]
            for (value, footprint, part), refs in ordered]
    return rows, bom_refs


def write_csv(path, header, rows):
    with path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.writer(handle, quoting=csv.QUOTE_ALL)
        writer.writerow(header)
        writer.writerows(rows)


def make_archive(files):
    expected = {f"{PROJECT}-{layer.replace('.', '_')}.gbr" for layer in LAYERS}
    expected.update(f"{PROJECT}-{suffix}" for suffix in ("PTH.drl", "NPTH.drl", "job.gbrjob"))
    actual = {p.name for p in files.iterdir() if p.suffix in (".gbr", ".drl", ".gbrjob")}
    if actual != expected:
        raise ValueError(f"Unexpected fabrication file set: {actual ^ expected}")
    job = json.loads((files / f"{PROJECT}-job.gbrjob").read_text(encoding="utf-8"))
    if any(item["Path"] not in expected for item in job["FilesAttributes"]):
        raise ValueError("Gerber job references an unexpected file")
    archive = files / "kinisi.zip"
    with zipfile.ZipFile(archive, "w", zipfile.ZIP_DEFLATED, compresslevel=9) as zipped:
        for name in sorted(expected):
            zipped.write(files / name, name)
    with zipfile.ZipFile(archive) as zipped:
        if zipped.testzip() is not None or set(zipped.namelist()) != expected:
            raise ValueError("Gerber archive verification failed")
        for name in expected:
            if zipped.read(name) != (files / name).read_bytes():
                raise ValueError(f"Archive content differs: {name}")


def publish_files(stage, output):
    """Replace only generated files, restoring previous files if publishing fails."""
    output = output.resolve()
    output.mkdir(parents=True, exist_ok=True)
    transaction = Path(tempfile.mkdtemp(prefix=".publish-", dir=output)).resolve()
    if transaction.parent != output:
        raise ValueError("Unexpected publishing directory")
    cleanup, replaced = True, []
    try:
        backup, ready = transaction / "backup", transaction / "ready"
        backup.mkdir()
        ready.mkdir()
        sources = sorted(stage.iterdir())
        for source in sources:
            target = output / source.name
            if target.is_symlink() or (target.exists() and not target.is_file()):
                raise ValueError(f"Refusing to overwrite non-regular file: {target}")
            if target.exists():
                shutil.copy2(target, backup / source.name)
            shutil.copy2(source, ready / source.name)
        try:
            for source in sources:
                (ready / source.name).replace(output / source.name)
                replaced.append(source.name)
                if digest(source) != digest(output / source.name):
                    raise OSError(f"Published file verification failed: {source.name}")
        except Exception:
            try:
                for name in reversed(replaced):
                    if (backup / name).exists():
                        (backup / name).replace(output / name)
                    else:
                        (output / name).unlink()
            except Exception as error:
                cleanup = False
                raise RuntimeError(f"Could not restore all previous outputs; backups kept at {backup}") from error
            raise
    finally:
        if cleanup:
            # The resolved transaction is a freshly created direct child of output.
            shutil.rmtree(transaction)


def generate(cli, output):
    version = run_cli(cli, "version")
    match = re.search(r"\b(\d+)\.\d+", version)
    if not match or int(match[1]) < 10:
        raise ValueError(f"KiCad 10 or newer required; found {version}. Use --kicad-cli PATH")
    board, schematic = ROOT / f"{PROJECT}.kicad_pcb", ROOT / f"{PROJECT}.kicad_sch"
    if not board.is_file() or not schematic.is_file():
        raise FileNotFoundError("Saved board or top-level schematic is missing")
    before = source_hashes(ROOT)
    metadata = footprint_fields(board.read_text(encoding="utf-8"))
    print(f"KiCad {version}; reading the saved design in {ROOT}")
    with tempfile.TemporaryDirectory(prefix="kinisi-manufacturing-") as temporary:
        stage = Path(temporary)
        files = stage / "files"
        files.mkdir()
        checks = run_checks(cli, board, schematic, stage)
        netlist, raw_pos = stage / "netlist.xml", stage / "raw-pos.csv"
        run_cli(cli, "sch", "export", "netlist", "--format", "kicadxml",
                "--output", netlist, schematic)
        run_cli(cli, "pcb", "export", "pos", "--format", "csv", "--units", "mm",
                "--side", "both", "--smd-only", "--exclude-dnp", "--use-drill-file-origin",
                "--output", raw_pos, board)
        with raw_pos.open(newline="", encoding="utf-8-sig") as handle:
            raw = list(csv.DictReader(handle))
        bom, bom_refs = build_bom(netlist, raw, metadata)
        placements = build_placements(raw, metadata, bom_refs)
        write_csv(files / f"{PROJECT}-BOM.csv", BOM_HEADER, bom)
        write_csv(files / f"{PROJECT}-SMD-pos.csv", POS_HEADER, placements)
        run_cli(cli, "pcb", "export", "gerbers", "--layers", ",".join(LAYERS),
                "--no-protel-ext", "--output", str(files) + "/", board)
        run_cli(cli, "pcb", "export", "drill", "--format", "excellon", "--drill-origin",
                "absolute", "--excellon-units", "mm", "--excellon-separate-th",
                "--output", str(files) + "/", board)
        make_archive(files)
        if source_hashes(ROOT) != before:
            raise RuntimeError("Source files changed during export; save the design and rerun")
        record = {
            "generated_at": datetime.now().astimezone().isoformat(),
            "kicad_version": version, "sources_sha256": before,
            "outputs_sha256": {p.name: digest(p) for p in sorted(files.iterdir())},
            "bom_groups": len(bom), "smd_references": len(placements),
            "checks": checks, "zone_fill": "Saved PCB zone fill; CAD files are not rewritten",
            "placement_origin": "KiCad drill/place origin with component FT offsets",
            "inventory_rechecked": False,
            "assembly_preview_verified": False,
        }
        (files / "generation.json").write_text(json.dumps(record, indent=2) + "\n", encoding="utf-8")
        publish_files(files, output)
    print(f"Generated {len(bom)} BOM groups / {len(placements)} SMD placements in {output}")
    print("Upload kinisi.zip, smart_motor_controller-BOM.csv and smart_motor_controller-SMD-pos.csv.")
    print("Confirm JLCPCB allocation and placement preview; this command does not recheck live stock.")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--kicad-cli", help="Path to KiCad CLI 10 or newer")
    parser.add_argument("--output-dir", type=Path, default=ROOT / "manufacturing",
                        help="Output folder (default: repository manufacturing/)")
    args = parser.parse_args()
    try:
        generate(find_cli(args.kicad_cli), args.output_dir.resolve())
    except (OSError, ValueError, RuntimeError, ET.ParseError) as error:
        print(f"Export failed: {error}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
