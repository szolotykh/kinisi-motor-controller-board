# Assembly files — v0.3.1, checked 2026-09-21

The SMD BOM and SMD-pos files contain the same 71 top-side references (41 BOM
groups). The all-pos file includes all 89 footprints and is reference only.
Eleven through-hole components are listed separately in manual-assembly.csv.

The planned order is **five boards with JLCPCB SMD assembly**: 355 fitted SMD
parts before assembly attrition, including 20 motor drivers and 20 shunts.
Purchase five fuse holders, five 10 A inserts and five 15 A inserts separately;
only five inserts are fitted at a time. Quantities in separate-purchase.csv are
per board. JLCPCB's actual order flow must confirm stock, attrition, lead time,
and placement orientation before payment.

The fabrication fixes are applied and outputs regenerated. Copper-to-edge
clearance is 0.30 mm, NPTH-to-copper clearance is at least 0.20 mm. Most printed
legend text is at least 1.0 mm high with a 0.15 mm stroke, but the resistor and
capacitor references are 0.7 mm high with 0.11 mm strokes by layout choice;
they are below [JLCPCB's published silkscreen minimum](https://jlcpcb.com/capabilities/Capab)
and may not print legibly. Confirm the fabrication preview before ordering.
Current PCB DRC, schematic parity, and ERC report zero violations and
unconnected items with saved zone fill. The project DRC setup ignores some
silkscreen and text-height checks. The placement CSVs were regenerated from
the saved PCB; all 89 centers and rotations were checked against it. Sixty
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
recommended pattern. Confirm solder coverage in the JLCPCB assembly review.
[GCT drawing](https://gct.co/files/drawings/usb4105.pdf).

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

The final order preview must confirm five usable J10/C3025063 USB connectors,
all other parts plus attrition, and pin 1/polarity/rotation of all 71 SMD parts.
The earlier public J10 listing showed overseas stock but zero canPresaleNumber;
public InStock status does not establish order allocation. No order has been
placed or paid.

The [2026-09-19 review](../docs/v0.3.1/power-layout-review-2026-09-19.md) is historical.
Motor, regulator, fuse coordination and 24 V input-transient qualification need
prototype measurements. The 3.224 A current limit and 15 A fuse do not establish
continuous board ratings. Check total 3.3 V loading against the 1 A D201 stage,
and validate startup/load transients and regeneration before high-load use.
