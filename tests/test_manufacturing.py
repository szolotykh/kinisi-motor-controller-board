"""Regressions for part selection, placement offsets and preserving good outputs."""

import contextlib
import io
from pathlib import Path
import sys
import tempfile
import unittest
from unittest.mock import patch
import xml.etree.ElementTree as ET

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "manufacturing"))
import generate
from export_placement import build_placements, placement_values


def netlist(path, components):
    root = ET.Element("export")
    parent = ET.SubElement(root, "components")
    for ref, value, footprint, fields in components:
        comp = ET.SubElement(parent, "comp", ref=ref)
        ET.SubElement(comp, "value").text = value
        ET.SubElement(comp, "footprint").text = footprint
        fields_node = ET.SubElement(comp, "fields")
        for name, text in fields.items():
            ET.SubElement(fields_node, "field", name=name).text = text
    ET.ElementTree(root).write(path, encoding="utf-8")


class ManufacturingTests(unittest.TestCase):
    def setUp(self):
        self.temporary = tempfile.TemporaryDirectory(prefix="kinisi-export-test-")
        self.addCleanup(self.temporary.cleanup)
        self.root = Path(self.temporary.name)
        self.row = {"Ref": "J10", "Val": "USB_C", "Package": "J10_USB4105",
                    "PosX": "3.650000", "PosY": "-15.600000", "Rot": "-90.000000", "Side": "top"}
        self.fields = {"LCSC Part #": "C5184243", "FT Position Offset": "0,1.3025", "FT Origin": "Anchor"}

    def test_bom_uses_schematic_selection_and_only_fitted_smd_references(self):
        path = self.root / "net.xml"
        netlist(path, [
            ("J10", "USB_C", "Kinisi_Board:J10_USB4105", self.fields),
            ("J1", "THT connector", "Header", {"LCSC Part #": "C123"}),
            ("R1", "DNP", "R_0603", {"LCSC Part #": "C456"}),
        ])
        bom, parts = generate.build_bom(path, [self.row], {"J10": self.fields})
        self.assertEqual(bom, [["USB_C", "J10", "USB4105", "C5184243"]])
        self.assertEqual(parts, {"J10": "C5184243"})

    def test_stale_pcb_part_or_offset_is_rejected(self):
        path = self.root / "net.xml"
        netlist(path, [("J10", "USB_C", "Kinisi_Board:J10_USB4105", self.fields)])
        for changed in ({"LCSC Part #": "C3025063"}, {"FT Position Offset": "0,0"}):
            stale = dict(self.fields, **changed)
            with self.subTest(changed=changed), self.assertRaises(ValueError):
                generate.build_bom(path, [self.row], {"J10": stale})

    def test_grouping_ignores_reference_prefix_but_sorts_references_naturally(self):
        path = self.root / "net.xml"
        refs = ["R10", "R2", "R1"]
        fields = {"LCSC Part #": "C789"}
        netlist(path, [(ref, "1K", f"Kinisi_Board:{ref}_R_0603", fields) for ref in refs])
        raw = [dict(self.row, Ref=ref, Val="1K", Package=f"{ref}_R_0603") for ref in refs]
        bom, _ = generate.build_bom(path, raw, {ref: fields for ref in refs})
        self.assertEqual(bom, [["1K", "R1,R2,R10", "R_0603", "C789"]])

    def test_j10_offset_is_applied_once_and_independent_of_rotation_correction(self):
        with contextlib.redirect_stdout(io.StringIO()):
            first = build_placements([self.row], {"J10": self.fields}, {"J10": "C5184243"})
            second = build_placements([self.row], {"J10": self.fields}, {"J10": "C5184243"})
            corrected = placement_values(self.row, dict(self.fields, **{"FT Rotation Offset": "90"}))
        self.assertEqual(first, second)
        self.assertEqual(first[0][3:6], ["4.952500", "-15.600000", "-90.000000"])
        self.assertEqual(corrected, ("4.952500", "-15.600000", "0.000000"))
        self.assertEqual(self.row["PosX"], "3.650000")

    def test_position_axes_and_invalid_offsets(self):
        with contextlib.redirect_stdout(io.StringIO()):
            for angle, expected in [(0, (1, 2)), (90, (-2, 1)), (180, (-1, -2)), (-90, (2, -1))]:
                row = dict(self.row, PosX="0", PosY="0", Rot=str(angle))
                x, y, _ = placement_values(row, {"FT Position Offset": "1,2"})
                self.assertEqual((float(x), float(y)), expected)
            for value in ("2", "1,2,3", "nan,0", "0,inf"):
                with self.subTest(value=value), self.assertRaises(ValueError):
                    placement_values(self.row, {"FT Position Offset": value})
            with self.assertRaises(ValueError):
                placement_values(dict(self.row, Side="bottom"), self.fields)

    def test_failed_checks_preserve_existing_package(self):
        output = self.root / "manufacturing"
        output.mkdir()
        previous = output / "kinisi.zip"
        previous.write_bytes(b"previous verified package")
        (self.root / f"{generate.PROJECT}.kicad_pcb").write_text("(kicad_pcb)")
        (self.root / f"{generate.PROJECT}.kicad_sch").write_text("(kicad_sch)")
        with patch.object(generate, "ROOT", self.root), \
             patch.object(generate, "run_cli", return_value="10.0.6"), \
             patch.object(generate, "run_checks", side_effect=RuntimeError("DRC failed")), \
             contextlib.redirect_stdout(io.StringIO()), self.assertRaises(RuntimeError):
            generate.generate("kicad-cli", output)
        self.assertEqual(previous.read_bytes(), b"previous verified package")
        self.assertEqual([p.name for p in output.iterdir()], ["kinisi.zip"])

    def test_publishing_rolls_back_on_a_locked_output(self):
        stage, output = self.root / "stage", self.root / "manufacturing"
        stage.mkdir()
        output.mkdir()
        for name in ("a.csv", "b.csv"):
            (stage / name).write_text("new " + name)
            (output / name).write_text("old " + name)
        (output / "README.md").write_text("keep these instructions")
        replace = Path.replace

        def fail_second(source, target):
            if source.parent.name == "ready" and source.name == "b.csv":
                raise PermissionError("file in use")
            return replace(source, target)

        with patch.object(Path, "replace", fail_second), self.assertRaises(PermissionError):
            generate.publish_files(stage, output)
        self.assertEqual((output / "a.csv").read_text(), "old a.csv")
        self.assertEqual((output / "b.csv").read_text(), "old b.csv")
        self.assertEqual((output / "README.md").read_text(), "keep these instructions")
        self.assertFalse(list(output.glob(".publish-*")))


if __name__ == "__main__":
    unittest.main()
