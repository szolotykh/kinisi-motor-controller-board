# Manufacturing candidates

Use the root [gerber](../gerber/) and [assembly](../assembly/) files regenerated
on 2026-09-21 after the pre-order fabrication fixes. The SMD BOM and placement
file agree on 71 top-side parts in 41 BOM groups. Current PCB DRC, schematic
parity, and ERC report zero violations and zero unconnected items with saved
zone fill. The project DRC configuration ignores some silkscreen and
text-height checks.

The placement CSVs were regenerated from the saved PCB and all 89 centers and
rotations checked. Sixty 0.20 mm track segments are now
0.25 mm, with a 0.1 mm USB CC2 bend adjustment and one redundant overlapping
NRST segment removed. Copper edge/NPTH clearances, the L201 land pattern and
header drills remain corrected. Exact manual header selections and quantities
for five boards are in
[separate-purchase.csv](../assembly/separate-purchase.csv).

Resistor and capacitor reference labels are 0.7 mm high with 0.11 mm strokes
by layout choice. This is below [JLCPCB's published 1.0 mm height and 0.15 mm
line-width guidance](https://jlcpcb.com/capabilities/Capab); those labels may
print poorly or be omitted. Review the actual fabrication preview before order
or restore larger markings if their legibility is required.

Before payment, complete JLCPCB's actual part-allocation and orientation
preview, stackup/copper-weight selection and thermal-via assembly DFM review.
See the [assembly notes](../assembly/README.md). These files are a prototype
candidate; they do not qualify continuous current or 24 V transient operation.

All dated packages under this directory are historical snapshots. Do not mix
them with the current root files.
