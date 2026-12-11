> Superseded layout: see [the on-board fuse review](onboard-fuse-review-2026-09-17.md) for the current design. This document records the preceding external-fuse snapshot.

# Input protection and rear motor supply - 2026-09-16

This is the current review for the uncommitted input-protection change on v0.3.1.
The previous warning-cleanup review describes commit `7ee512c` and is historical.
The user's later motor-output trace removals were retained. The starting board,
project and libraries were backed up before editing; no stash was reapplied.

## Implemented circuit

External supply positive -> cable fuse F201 -> J9 pin 2 / VIN_FUSED -> Q201 ->
VMOTORS -> all four motor drivers and D2 / buck supply. Supply ground stays common.
F201 is explicitly off-board and excluded from the PCB assembly BOM and placement
files. Use a DC-rated blade fuse and holder rated for at least 32 V, installed close
to the source. Fuse amperage remains dependent on cable ampacity, ambient temperature,
actual aggregate input current and startup duration; it is not set to the sum of the
four motor trip currents without testing.

U202 is [TI LM74500QDDFRQ1](https://www.ti.com/lit/ds/symlink/lm74500-q1.pdf),
JLCPCB C5219210. SOURCE and EN connect to VIN_FUSED; GATE drives Q201; C208 connects
VCAP to SOURCE. NC pins are marked unused. This controller permits regeneration
back toward the supply. It does not clamp supply overvoltage.

Q201 is [TI CSD18540Q5B](https://www.ti.com/lit/ds/symlink/csd18540q5b.pdf),
JLCPCB C86513, a 60 V N-channel MOSFET with +/-20 V gate rating. Source faces the
input and drain feeds VMOTORS. At the 25 C maximum 2.2 milliohm on-resistance,
13 A gives about 0.37 W conduction loss; hot resistance and PCB thermal behavior
still require measurement. This calculation is not a 13 A continuous board rating.
The custom Q201 footprint follows the manufacturer's page 9 copper and stencil
dimensions, including separate paste apertures. Its pad numbers match the symbol.
The library datum has pin 1 at upper left, matching the device top-view convention;
Q201 is placed at +90 degrees. Its physical source pads face the connector and the
gate is at the lower right. Confirm this orientation in the assembler's placement preview.
U202 uses the installed Texas DDF0008A footprint checked against the package drawing.

C208 is 220 nF / 50 V / X7R / 0603, CCTC TCC0603X7R224K500CT, C344195.
C209 is 100 nF / 50 V / X7R / 0603, YAGEO CC0603KRX7R9BB104, C14663.
All four new component IDs matched their exact manufacturer part numbers and were
listed in stock at JLCPCB during this review. Timestamped public-page evidence is
in [the sourcing record](input-protection-sourcing.json); availability is not reserved.
C208's nominal value provides margin above the controller's 100 nF requirement,
but its effective capacitance over bias, tolerance and temperature has not been
established from a part-specific curve. Confirm >=100 nF at the operating gate-pump
voltage before production; the linked supplier datasheet download returned HTTP 403.

## Layout changes

- The main VMOTORS bus is now a broad B.Cu region below the motor drivers.
  Short F.Cu islands connect each VM pin, bypass capacitor and bulk capacitor.
- Each motor supply branch uses six 0.30 mm drill / 0.70 mm diameter vias.
  Q201 has fourteen such drain-to-bus vias outside its solder pads. Two additional
  VM vias serve D2 and the existing VM test point. Two small vias route the gate.
  The remaining new vias are ground connections or replacements for moved +3V3 connections.
- The buck converter group moved up 3 mm. Its internal compensation, feedback,
  switch node and output-capacitor arrangement were preserved. C202 and D2 were
  repositioned beside the input-protection stage and their supply wiring rerouted.
  The power LED remains beside the converter. The +3V3 test point and its label
  moved to clear the group. The reset and boot switches did not need moving.
- All original footprint IDs, pad sizes, holes and component sides were retained.
  USB, SWD, MCU, all motor drivers, terminals and the four 0603 shunts stayed in place.
  In1.Cu remains +3V3; In2.Cu remains GND. No inner-layer signal tracks were added.
- The input '+' and protected VM test-point labels were adjusted to match the new circuit.

## Verification

| Check | Result |
|---|---|
| Native KiCad 10.0.6 DRC | 0 errors, 0 warnings |
| Native KiCad ERC | 0 errors, 0 warnings |
| Unconnected items / schematic parity issues | 0 / 0 |
| Board pad nets vs exported schematic netlist | All match |
| Original footprint patterns and holes | Preserved |
| Components on top / total footprints | 88 / 88 |
| Inner-layer tracks | 0 |
| New via centers inside SMD copper pads | 0 |
| Non-45-degree tracks above 0.01 mm tolerance | 0 |
| Routing vias | 186 total; 46 new, 3 old removed |
| Assembly BOM and SMD placements | Same 71 references, 40 BOM groups |
| Manual assembly / full placement inventory | 10 / 88 references |

All previously ignored check categories are enabled. The existing narrow courtyard
rule for three interlocking motor-terminal pairs is unchanged. No findings were
excluded to obtain these results. The actual exported top, back and schematic images
were inspected; the pad audit specifically caught and removed candidate motor-power
vias that overlapped bulk-capacitor pads before this version was applied.

The final PCB SHA-256 is `04771efd1f57f1c2b45af0dd9036f47bcc5932eafbf5d73e0fceba9cd8623b54`.

- [Top copper image](input-protection-top.png)
- [Back copper image](input-protection-back.png)
- [Protection schematic](input-protection-schematic.png)
- [Full schematic PDF](input-protection-schematic.pdf)
- [DRC report](input-protection-drc.json), [ERC report](input-protection-erc.json)
- [Geometry/net audit](input-protection-audit.json)

Gerbers, separate plated/non-plated drills, BOM and placement files were regenerated.
The manufacturing candidate is `production/v0.3.1-input-protection-2026-09-16/`.
Its manifest ties CAD source hashes to output files. The fabrication ZIP was checked
for integrity and byte-for-byte agreement with the generated Gerbers and drills.

## Remaining qualification

Reverse input, hot plug, startup, regenerative braking and thermal tests have not
been performed on hardware. Use a current-limited source for initial bring-up and
verify both supply polarities with the external fuse fitted. Check gate-to-source
voltage, protected output, shunt RMS power, driver temperatures and regulator stability
at the intended loads. Select the actual fuse and cable ratings from those results.
This change does not resolve the existing upper-supply transient margin or the
0.1 ohm / 0.5 W shunts' sustained-current limitation.

Inherited sourcing/mechanical items remain in the [previous review](review-2026-09-16.md):
0603 shunt availability, terminal 1.2 mm holes versus the supplier's 1.5 mm recommendation,
J310 part/footprint correspondence, and L201 dimensions/ratings. The former editor-buffer
uncertainty is historical; this review describes verified files on disk. No purchase,
assembly upload, Git commit or push was made for this change.
