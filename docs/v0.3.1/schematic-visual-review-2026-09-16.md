> Superseded layout: see [the on-board fuse review](onboard-fuse-review-2026-09-17.md) for the current design. This document records the preceding external-fuse snapshot.

# Schematic export review - 2026-09-16

Re-exported the saved project through KiCad 10.0.6 and visually inspected all five
rendered pages: controller, power, motors/encoders, USB, and input protection.
The current [schematic PDF](input-protection-schematic.pdf) includes the new circuit.
No CAD or manufacturing data was changed during this review.

## Passed checks

- ERC reports zero errors and warnings with the existing enabled checks.
- F201 is explicitly an external fuse, excluded from PCB and assembly BOM.
  Its downstream net is VIN_FUSED at J9 pin 2.
- Q201 source pins 1/2/3 face VIN_FUSED; drain pad 5 feeds VMOTORS.
  U202 EN and SOURCE connect to VIN_FUSED; GATE connects to Q201 gate.
- C208 connects between VCAP and SOURCE, and C209 between VIN_FUSED and GND.
- All four motor VM pins and D2's anode connect to protected VMOTORS.
  D2's cathode and the buck VIN connect through BACK_IN. USB +5V remains diode-ORed
  onto BACK_IN through D1.
- SWD pin 5 remains +3V3. USB D+/D-, CC resistors, VBUS sensing and motor pin labels
  remain present and legible in the export.
- New protection symbols, notes, labels and sheet references are readable without
  clipping. The schematic load/export and netlist checks agree on these connections.

## Documentation findings

These pre-existing annotations need reconciliation; ERC does not detect them.

| Sheet | Finding |
|---|---|
| Power | Note says inductors should be 6.8 uH, while fitted L201 is 10 uH. The intended value must follow regulator design/validation. |
| Power | Title-block comment says input 5-12 V, while the PCB is marked 6.5-28 V. These are inconsistent labels, not a validated operating-range determination. |
| Power | Soft-start note gives a 10 nF example while fitted C205 is 8.2 nF. The example should be identified as such or updated. |
| Controller | SW102 sits in the BOOT circuit but retains the value SW_NRST. The BOOT0 connection is correct; the displayed name is misleading. |

The [current design review](input-protection-review-2026-09-16.md) still governs
fuse amperage, C208 effective capacitance and hardware qualification. A clean ERC
and readable export do not establish motor-current or regulator-stability ratings.
Source/PDF hashes and the automated pin-check count are in
[the verification record](schematic-export-verification.json).
