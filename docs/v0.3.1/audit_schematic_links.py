"""Check schematic symbol identities against PCB links, beyond DRC parity.

Run with KiCad's Python: audit_schematic_links.py BOARD EXPORTED_KICAD_XML
Export XML with: kicad-cli sch export netlist --format kicadxml -o NETLIST SCH
This audit is read-only; it does not relink by reference or save the board.
"""
import collections
import json
import sys
import xml.etree.ElementTree as ET

import pcbnew


def audit(board_path, netlist_path):
    board = pcbnew.LoadBoard(board_path)
    components = ET.parse(netlist_path).findall("./components/comp")
    expected = {}
    errors = []
    for component in components:
        ref = component.attrib["ref"]
        if ref.startswith("#") or not component.findtext("footprint"):
            continue
        if ref in expected:
            errors.append(f"Duplicate schematic reference: {ref}")
        sheet = component.find("sheetpath").attrib["tstamps"]
        expected[ref] = {
            sheet + stamp for stamp in component.findtext("tstamps").split()
        }

    footprints = list(board.GetFootprints())
    refs = collections.Counter(fp.GetReference() for fp in footprints)
    paths = collections.Counter(fp.GetPath().AsString() for fp in footprints)
    for ref, count in refs.items():
        if count != 1:
            errors.append(f"Duplicate PCB reference: {ref} ({count})")
    for path, count in paths.items():
        if path not in ("", "/") and count != 1:
            errors.append(f"Duplicate PCB symbol link: {path} ({count})")

    matched = 0
    for fp in footprints:
        ref = fp.GetReference()
        path = fp.GetPath().AsString()
        if ref not in expected:
            if not fp.GetAttributes() & pcbnew.FP_BOARD_ONLY:
                errors.append(f"PCB footprint has no schematic component: {ref}")
        elif path not in expected[ref]:
            errors.append(f"{ref}: link {path!r}; expected {sorted(expected[ref])}")
        else:
            matched += 1
    for ref in expected.keys() - refs.keys():
        errors.append(f"Missing PCB footprint: {ref}")
    return {
        "schematic_components": len(expected),
        "pcb_footprints": len(footprints),
        "matched_symbol_links": matched,
        "errors": errors,
    }


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("Usage: audit_schematic_links.py BOARD EXPORTED_KICAD_XML")
    result = audit(*sys.argv[1:])
    print(json.dumps(result, indent=2))
    raise SystemExit(bool(result["errors"]))
