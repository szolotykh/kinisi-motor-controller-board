# Manufacturing candidates

Use the current [manufacturing files](../manufacturing/README.md). Run
`python manufacturing/generate.py` to rebuild the package from the saved KiCad
design; [generation.json](../manufacturing/generation.json) records its latest
generation timestamp and checks. The SMD BOM and placement
file agree on 71 top-side parts in 40 BOM groups. Current PCB DRC, schematic
parity, and ERC report zero violations and zero unconnected items with saved
zone fill. The project DRC configuration ignores some silkscreen and
text-height checks.

The SMD placement CSV is generated with `manufacturing/export_placement.py` from
the saved PCB and its persistent rotation and position offset fields.
J10 includes the user-requested 2 mm rightward CPL offset; its alignment still
needs confirmation in JLCPCB's preview. Calculated rotations include U2=270,
Q201=0, U202=0 and U301-U304=180 degrees. Confirm final model orientation in JLCPCB's preview as described in
the assembly notes. Sixty 0.20 mm track segments are now
0.25 mm, with a 0.1 mm USB CC2 bend adjustment and one redundant overlapping
NRST segment removed. Copper edge/NPTH clearances, the L201 land pattern and
header drills remain corrected. The front silkscreen also marks pad 2/anode
with `+` for D1, D2, D3, D101, D201 and D301. Exact manual header selections and quantities
for five boards are in
[separate-purchase.csv](../manufacturing/separate-purchase.csv).

Resistor and capacitor reference labels are 0.7 mm high with 0.11 mm strokes
by layout choice. This is below [JLCPCB's published 1.0 mm height and 0.15 mm
line-width guidance](https://jlcpcb.com/capabilities/Capab); those labels may
print poorly or be omitted. Review the actual fabrication preview before order
or restore larger markings if their legibility is required.

Before payment, complete JLCPCB's actual part-allocation and orientation
preview, stackup/copper-weight selection and thermal-via assembly DFM review.
See the [assembly notes](../manufacturing/README.md). These files are a prototype
candidate; they do not qualify continuous current or 24 V transient operation.

The dated packages under this directory retain historical fabrication and
verification records. Their duplicate BOM and placement CSVs were removed to
prevent accidental ordering. Use only the current files in `manufacturing/`.
