# Manufacturing files — Kinisi Nano V1.0 (v0.3.1)

All current fabrication and assembly files are in this directory. Upload these
three files to JLCPCB:

| Order input | File |
|---|---|
| PCB fabrication | [kinisi.zip](kinisi.zip) |
| SMD assembly BOM | [smart_motor_controller-BOM.csv](smart_motor_controller-BOM.csv) |
| SMD component placement | [smart_motor_controller-SMD-pos.csv](smart_motor_controller-SMD-pos.csv) |

The individual Gerbers, drill files and Gerber job file are also here.
`manual-assembly.csv` and `separate-purchase.csv` describe parts fitted manually;
they are not the JLCPCB SMD BOM. `stock-check.json` records the dated inventory
check. Historical packages under `production/` are not current order files.

### QR code and serial number

The 5 × 5 mm solid square on the back silkscreen below the SWD header marks the
QR position. In JLCPCB's **Mark on PCB** options, select **2D barcode & Number**,
**QR code**, **5 × 5 mm**, and **Specify Position**. Set the prefix to `KN10`
for the **Kinisi Nano V1.0** model printed on the board. Remove the random
unique-number field and start the first run at `0001`. For unit `0001`, the
QR code reads `KN100001` and the text beneath it reads `0001`. Check the
starting value on subsequent orders to avoid reusing serials. Select **Confirm
Production File** and check the back-side marking before fabrication.
[JLCPCB marking guide](https://jlcpcb.com/help/article/how-to-mark-on-pcb)

### Regenerate the complete package

Save the PCB and all schematic sheets in KiCad, then run from the repository:

```powershell
python manufacturing/generate.py
```

Requires Python 3.10+ and KiCad CLI 10 or newer; no extra Python packages.
KiCad is detected automatically, or select it with `--kicad-cli "C:\path\to\kicad-cli.exe"`.
The default output is this `manufacturing/` directory; `--output-dir PATH`
can generate a separate preview package.

The command checks DRC, schematic parity and ERC using the project settings,
rebuilds the SMD BOM from a fresh schematic export, checks it against the PCB,
and applies the saved rotation and X/Y placement offsets. It exports all 11
Gerber layers, separate plated/non-plated drills and the job file, then builds
and verifies `kinisi.zip`. It uses the saved zone fills and does not edit CAD
files. Refill zones and save in KiCad before running if the layout changed.

Files are staged until checks and exports succeed. A source change during the
run aborts the export; a failed file replacement restores the previous outputs.
Temporary export files are removed. [generation.json](generation.json) records
the source/output hashes, generation time, part counts and configured ignored
checks. Live stock and final JLCPCB preview alignment are not checked by the
script; the existing inventory report keeps its original timestamp.

Run the exporter regression checks with `python -B -m unittest discover -s tests`.

The SMD BOM and SMD-pos files contain the same 83 top-side references (44 BOM
groups). These are the only order BOM and placement CSVs in the repository.
Eleven through-hole components are listed separately in manual-assembly.csv.

C209, C301, C303, C305 and C307 use YAGEO
**CC0603KRX7R9BB104 / JLCPCB C14663 (Basic)**: 100 nF, 50 V, X7R, ±10%,
0603. The user selected this original part again in place of C282519 on 2026-09-27.
Consolidated values, footprints and placement offsets are retained. The earlier stock
report checked C282519; availability of the restored C14663 has not been rechecked.

The planned order is **five boards with JLCPCB SMD assembly**: 415 fitted SMD
parts before assembly attrition, including 20 motor drivers and 20 shunts.
Purchase five fuse holders, five 10 A inserts and five 15 A inserts separately;
only five inserts are fitted at a time. Quantities in separate-purchase.csv are
per board. JLCPCB's actual order flow must confirm stock, attrition, lead time,
and placement orientation before payment.

The fabrication fixes are applied. The latest export timestamp and checks are
recorded in [generation.json](generation.json), with the saved component rotation
and X/Y offsets applied to the placement file. Copper-to-edge
clearance is 0.30 mm, NPTH-to-copper clearance is at least 0.20 mm. Most printed
legend text is at least 1.0 mm high with a 0.15 mm stroke, but the resistor and
capacitor references are 0.7 mm high with 0.11 mm strokes by layout choice;
they are below [JLCPCB's published silkscreen minimum](https://jlcpcb.com/capabilities/Capab)
and may not print legibly. Confirm the fabrication preview before ordering.
Current PCB DRC, schematic parity, and ERC report zero violations and
unconnected items with saved zone fill. The project DRC setup ignores some
silkscreen and text-height checks. The SMD placement CSV was regenerated from
the saved PCB; all 83 placements were checked against the source coordinates
and saved component offsets. Supplier-specific rotation and position
corrections are read from component fields as documented below. Sixty
0.20 mm tracks were widened to 0.25 mm, a USB
CC2 bend moved 0.1 mm, and a redundant overlapping NRST segment was removed.
This is a prototype candidate; the final JLCPCB allocation and
orientation preview is still required before payment.

F201 is the Keystone 3568 MINI blade fuse **holder**, C5249699. It is included in
the manual list, not the SMD BOM. The selected prototype insert is **Littelfuse
0297015.L: 15 A, 32 V DC, standard MINI blade**, purchased separately and fitted
into F201. **Purchase both fuse ratings for prototype testing:** one
**0297010.L (10 A)** and one **0297015.L (15 A)** per board, plus one holder, using
[separate-purchase.csv](separate-purchase.csv); the holder row there duplicates
F201 in the manual list for procurement, not an additional component. Fit only
one fuse at a time; the other is an alternative for testing. The 10 A insert is
for lower combined loads, while 15 A remains the selected four-motor prototype
insert. The fuse items have DigiKey order links; the same CSV also lists all manual
connectors and header quantities.

The 15 A insert is selected for the four-motor platform, replacing the initial
10 A prototype selection. It does not establish a 15 A continuous board rating.
Four motors at 3.2 A and full PWM duty could draw approximately 12.8 A plus
electronics from the supply; supply current differs from winding current at
lower duty. Littelfuse's typical derating table lists 13 A allowed fuse load at
20 degrees C and 12 A at 60 degrees C. Sustained maximum operation therefore
remains unqualified, and the permissible board load may be lower. The fuse is
not a precise current limiter: at 30 A, its specified
opening time is 0.15 to 5 seconds. Before approving operation, measure total input
current and startup pulses, validate wiring and PCB temperatures, and verify that
the protected current path withstands the fuse's fault-clearing energy. Do not
increase fuse amperage solely to prevent nuisance opening.

Selection sources (checked 2026-09-21):
- [Keystone 3568 compatibility](https://www.keyelco.com/product.cfm/product_id/306)
- [Littelfuse MINI 297 ratings, derating and opening times](https://www.littelfuse.com/assetdocs/littelfuse-datasheet-297-mini32v?assetguid=42c9dd21-a88e-4328-8e67-2f832444faf1)

Manual headers now use Samtec TSW parts. J310 uses **four TSW-104-07-G-S
single-row strips per board**, one strip across each motor's A/B/VE/GND row.
Buy **20 strips** for five boards. Its obsolete C213462 supplier ID is removed;
do not order that Amphenol part. J101/J104/J309 use TSW-107-07-G-D,
TSW-105-07-G-S and TSW-102-07-G-S respectively, five each. These four header
footprints have 1.02 mm finished holes per Samtec's recommended pattern. Posts
are 5.84 mm long above the insulator. Confirm mating cable housings suit that
post height; remove any molding flash between adjacent J310 strips if needed.
[Samtec drawing and recommended pattern](https://www.samtec.com/products/tsw-104-07-g-s).

L201 remains YJYCOIN YSPI0530-100M / C351099. Its corrected local footprint uses
2.0 x 2.5 mm pads at 5.0 mm pitch (7.0 mm overall span, 3.0 mm inner gap), from
the manufacturer's YSPI0530 family drawing. Its center and attached routing
remain in place. The unrelated Sunlord 3D-model reference was removed.
[Manufacturer family drawing, 2020-06 distributor archive](https://atta.szlcsc.com/upload/public/pdf/source/20200623/C351094_17389D97D1B03B4819FE4163F927344F.pdf).

J10 retains the GCT USB4105 locating-hole positions and 0.65 mm drills. Four
overlapping GND pad definitions have their locating-hole-facing edges trimmed
by 0.04 mm, giving a fabrication-compliant clearance while retaining the outer
pad edges. Pads are now 0.60 x 1.11 mm rather than the nominal 0.60 x 1.15 mm
recommended pattern. J10's selected replacement is **USB4105-GF-A-120 / C5184243**.
The `-120` option uses 1.20 mm shell stakes; the GCT signal-pad, shell-pad
and locating-hole pattern is shared with the blank and `-060` variants.
The 2026-09-27 dimensional recheck confirms the existing plated slots are
0.60 x 1.70 mm (rear) and 0.60 x 1.40 mm (front), on 8.64 mm lateral spacing;
the locating holes are 0.65 mm on 5.78 mm spacing. These match GCT's drawing.
The PCB is 1.6 mm thick. The longer stakes need no change to the land pattern.
J10 has a 1.3025 mm rightward CPL correction, stored as
`FT Position Offset=0,1.3025`; the routed footprint and copper stay in place.
This replaces the excessive 2.00 mm trial. Comparing our KiCad footprint with
the EasyEDA `USB-C-SMD_MC-311D` footprint linked from
[JLCPCB's C5184243 page](https://jlcpcb.com/partdetail/5849584-USB4105_GF_A120/C5184243)
gives a 1.3025 mm origin difference at the signal-pad row, with mounting-slot
and locating-hole comparisons agreeing within 0.001 mm. This establishes the
linked library's origin difference; JLCPCB's order-specific assembly model
still needs checking. Re-upload the CPL and confirm the signal pins and all
four shell tabs align in the 2D assembly preview before approving assembly.
Preserve this selected part when regenerating the BOM; do not restore the old
connector from a historical BOM or stock-check result.
Confirm solder coverage and connector orientation in the JLCPCB assembly review.
[GCT drawing](https://gct.co/files/drawings/usb4105.pdf).

D1, D2, D3, D101, D201 and D301 now have a `+` silkscreen mark beside pad 2,
the anode/positive side. Their saved rotations match their routed polarity:
D1, D2 and D301 are 180 degrees; D201, D3 and D101 are 0 degrees. The direction
of red reference text in JLCPCB's placement preview is not a polarity marker;
verify the cathode band or pin marker against the pads in the final preview.

D101's supplied close-up shows the negative terminal on the left and positive
terminal on the right, matching PCB pad 1 (cathode, to R102) and pad 2 (anode,
+3V3). Retain its 0-degree CPL orientation. The
[NATIONSTAR NCD0603R1 drawing](https://datasheet.lcsc.com/datasheet/pdf/664cda130edc050a37b1b5f37e35564f.pdf?productCode=C84263)
identifies pin 1 as cathode and pin 2 as anode. D101's white `+` was overlapping
its reference; it is now beside the right-hand pad at footprint-local (2.8, 0)
mm, with 1.0 mm text and a 0.15 mm stroke, in both the PCB and local library.

D3 has one footprint-owned `+` at local (2.2, 0) mm beside its right-hand
anode, using 1.0 mm text and a 0.15 mm stroke. The separate board-level `+`
was removed, and the retained mark was moved clear of the D3 reference.

The user accepted the existing motor-terminal holes based on actual use; use
the same terminals. This does not qualify arbitrary replacement lots. The
separate-purchase list deliberately does not endorse a new terminal SKU for
the retained 1.2 mm holes.

Suggested prototype fabrication: four layers, 1.6 mm FR-4, green mask, white
legend, ENIG, 1 oz outer and 1 oz inner copper. Confirm these weights and the
manufacturer's actual stackup in the quotation; do not silently accept the
default 0.5 oz inner copper. The 0.3 mm exposed-pad thermal vias need assembly
DFM review for solder loss; request a suitable filling/capping process or a
documented assembler acceptance of the existing paste/thermal-via pattern.
The CAD dielectric table is not an approved JLCPCB stackup.

The final order preview must confirm five usable J10/C5184243 USB connectors,
all other parts plus attrition, and pin 1/polarity/rotation of all 83 SMD parts.
The live JLCPCB inventory check on 2026-09-27 found zero available order quantity
for J10/C3020560 and U2/C15742 despite nonzero catalog stock. The final selected
parts are J10/C5184243 (3,782 available on recheck) and U2/C2054141
(24 available at the earlier complete BOM check).
U2 is **STM32F405RGT6TR**: ST defines TR as tape-and-reel packaging of the same
device, so the footprint, pinout and firmware target are unchanged.
[ST ordering information](https://www.st.com/resource/en/datasheet/stm32f405rg.pdf).
The earlier 40-part selection passed the inventory check for five boards, including
reported loss/minimum quantities. That check used C282519 and does not establish
availability of the current C14663 selection. See [stock-check.json](stock-check.json)
for the historical results. U202/C5219210 had 19 available at that check. Inventory
is not reserved; confirm allocation in the final order. No order has been placed or paid.

### Repeatable placement export

From the repository directory, run:

```powershell
python manufacturing/export_placement.py
```

This overwrites only `smart_motor_controller-SMD-pos.csv`. It runs a fresh KiCad
10 SMD export using the drill/place origin, checks the references and supplier
IDs against the BOM, then applies each footprint's hidden `FT Rotation Offset`
and `FT Position Offset` fields. Positive rotation is counterclockwise.
Repeated exports do not accumulate offsets. Temporary raw CSVs are removed
automatically.

The fields are saved in the schematic instances, PCB footprints and local
footprint library. Preserve them when synchronizing the PCB from the schematic.
The board footprints themselves must keep their routed orientations.

`FT Position Offset` contains `x,y` in millimetres in the footprint's local
axes: at zero PCB rotation, positive X points right and positive Y points up
in the top-view CPL. The exporter rotates this vector by the raw PCB angle,
independently of `FT Rotation Offset`. It uses the footprint anchor as its
origin, and rejects unsupported origin overrides and bottom-side corrections.

J10 has `FT Origin=Anchor` and `FT Position Offset=0,1.3025`. Its raw PCB angle is
-90 degrees, so this adds **1.3025 mm to CPL X and 0.00 mm to CPL Y**:
`(3.650000, -15.600000)` becomes `(4.952500, -15.600000)`. J10's exported
rotation remains -90 degrees. These properties are saved in the schematic,
PCB and local footprint; its selected part remains **C5184243**.

| References | LCSC part | FT Rotation Offset | Final CPL angle | Required pin-1 corner in top view |
|---|---|---:|---:|---|
| U2 | C2054141 | -90 | 270 | Upper-left |
| Q201 | C86513 | -90 | 0 | Lower-left |
| U202 | C5219210 | 180 | 0 | Lower-right |
| U301, U302, U303, U304 | C86590 | -90 | 180 | Upper-right |

The latest supplied preview shows U2 correctly aligned, U202 reversed, and the
four driver models with leads perpendicular to their PCB pad rows. The corrections
above address those mismatches. U201 and U3 now look aligned in the supplied
preview, but their earlier preview differed; any manual JLCPCB adjustments still
need to be reconciled with the saved CPL. No other rotation is declared verified.
Re-upload the corrected CPL and inspect package pin-1 marks and lead-to-pad
alignment before confirming assembly.

The subsequent close-up confirmed U2's package dot at the upper-left PCB marker;
retain its existing 270-degree CPL angle. Q201's supplied preview has its
orientation marker at the lower-right while the PCB pad-1 corner is lower-left.
Its -90-degree offset applies a clockwise quarter-turn (raw 90 to CPL 0).
Confirm the corrected Q201 preview against the lower-left pad-1 mark and ensure
the source/gate row lands on the bottom pads and the drain row on the top pads.
[TI Q201 pinout and package drawing](https://www.ti.com/lit/ds/symlink/csd18540q5b.pdf).

KiCad's standard position export does not apply custom fields. Use the command
above for this repository. Fabrication Toolkit also supports these offset fields;
if using that plugin, disable automatic translations when applying this table of
offsets relative to raw KiCad angles, to avoid adding a second library correction.
[Fabrication Toolkit field documentation](https://github.com/bennymeg/Fabrication-Toolkit#-%EF%B8%8F-offset-component-rotation).

The [2026-09-19 review](../docs/v0.3.1/power-layout-review-2026-09-19.md) is historical.
Motor, regulator, fuse coordination and 24 V input-transient qualification need
prototype measurements. The approximately 1.5 A nominal current limit and 15 A fuse do not establish
continuous board ratings. Check total 3.3 V loading against the 1 A D201 stage,
and validate startup/load transients and regeneration before high-load use.

R301-R304 now specify C2074770 (Panasonic ERJ-6DSFR10V, 0.1 ohm, 0.5 W, 0805).
R305-R312 use one 1.2 kohm / 1 kohm 0402 VREF divider per driver, using C25862
and C11702. Both divider types were checked in stock on 2026-11-17; the shunt
snapshot is dated 2026-11-14. Allocation is not reserved. The current export contains
44 BOM groups and 83 SMD placements. See the
[current-limit notes](../docs/v0.3.1/current-limit.md).
