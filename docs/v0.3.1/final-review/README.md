# Final board review — 2026-09-10

**Disposition: keep fabrication on hold.** The configured DRC/ERC pass, but the
review found unresolved component-rating, labeling and release-data issues.
This review did not change the PCB, schematic, libraries, rule settings or firmware.

Reviewed the saved v0.3.1 working tree using KiCad 10.0.6, including the current
J104 placement. PCB SHA-256:
`0fe3cd312d88bcac9705ec041833b1b90ce5958bd617e278ec36b4ffea60b378`.
Generated reports, images, input hashes and audit scripts were retained locally
and excluded from the board commit; this document records the review outcome.
Earlier revision notes and reports describe historical states; the findings below
apply to this saved board.

## Findings

### P1 — R301–R304 need a justified current/power rating

All four ISEN resistors are 0.15 ohm, 0603, LCSC C45879
(UNI-ROYAL 0603WAF150LT5E). This is a **0.1 W** part, not a power shunt.
The manufacturer's `WA` ordering code means 1/10 W.
[Manufacturer ordering information](https://www.royalohm.com/assets/pdf/products/smd/1.pdf).

Each DRV8870 VREF pin is connected to +3V3. The nominal trip point is
`3.3 / (10 × 0.15) = 2.2 A`. A sustained 2.2 A RMS through the shunt would
dissipate **0.726 W**. Even 1 A RMS dissipates 0.15 W; the 0.1 W rating
corresponds to only **0.816 A RMS before thermal derating**. Actual shunt RMS
depends on PWM, recirculation, motor load and stall duration; this is not a claim
that every motor operation dissipates 0.726 W. The present current limit does
not enforce the resistor's continuous thermal limit.
TI explicitly requires selecting the sense resistor for RMS power and temperature.
[DRV8870 datasheet, §§7.3.3 and 8.2.2.3](https://www.ti.com/lit/ds/symlink/drv8870.pdf).

Before release, either select suitable shunts and land patterns with thermal/pulse
margin for the intended operating envelope, or establish and enforce a lower
continuous current with validated startup/stall protection. Changing these parts
requires an electrical decision; it was not done during this review.

### P1 — Manufacturing outputs do not describe this board

`gerber/smart_motor_controller-F_Cu.gbr` identifies revision **0.1.1**, generated
by KiCad 7 on **2023-05-21**. The assembly BOM still specifies J10 as Micro-USB
and R103/R104 as C25118, whereas the current design uses USB-C C3025063 and
15-ohm C22810. New CC/VBUS/BOOT1 parts are absent from that BOM.
The PCB title block also remains revision **0.1.1**, dated **2021-04-24**, despite
v0.3.1 silkscreen and root schematic metadata.

Correct the PCB revision metadata, then regenerate and review Gerbers, drills,
BOM and placements together after design acceptance. Existing production files
must not be submitted for this revision. This was already on hold and remains so.

### P2 — J104's 3.3 V labels are displaced from pin 5

The wiring is correct: pins 1–5 are GND, SWCLK, SWDIO, NRST, +3V3.
Pin 5 is at **(135.03, 57.45) mm**, but both front/back `3.3V` labels remain
at **(130.60, 60.80) mm**, 4.43 mm left of that pin. The other four labels
are aligned with their pins. The detached voltage label can cause confusion
when connecting a probe or cable.

Move both voltage labels beneath pin 5, maintaining the same alignment as the
other labels, and verify front and mirrored back views. The issue was confirmed
in front, mirrored back and 3D renders.

### P2 — Regulator compensation needs validation

U201 has **C203 = 10 nF directly from COMP to GND**, with
**R202 = 30 kohm in series with C204 = 1 nF** in the parallel compensation branch.
That direct capacitance is much larger than the 47 pF used in TI's example with
a similar 30 kohm / 1 nF series branch. This materially changes the loop
response. The schematic also says the inductor should be 6.8 uH, while L201
and its part field specify 10 uH. The 10 kohm / 3.3 kohm feedback divider
targets approximately **3.224 V**, rather than exactly 3.300 V.

Recalculate compensation for the actual inductor, effective output capacitance
and load; then validate startup and load steps. **Instability is not proven by
this review**, and the TI example's capacitor should not be substituted blindly.
[TPS54331 datasheet, §§7.3.2 and 8.2.2.7](https://www.ti.com/lit/ds/symlink/tps54331.pdf).

### P2 — The marked 28 V maximum remains unqualified for motor transients

VMOTORS feeds U201 VIN through D2; the schematic contains no dedicated motor-bus
clamp. U201's recommended VIN maximum is **28 V**, with **30 V absolute maximum**.
The diode drop supplies little margin for supply tolerance or regenerative
voltage rise at a 28 V nominal input. The four 35 V capacitors do not establish
that the regulator is protected.

Qualify hot-plug, braking and reversal transients at the intended maximum supply
and wiring conditions, or revise the supply limit/protection design. No transient
waveforms were available, so this is an unresolved operating-envelope concern,
not a measured overvoltage failure.
[TPS54331 ratings, §6](https://www.ti.com/lit/ds/symlink/tps54331.pdf).

### P2 — A zero configured-warning count is not an all-checks pass

Nine DRC and three ERC tests are set to `ignore` in the existing project.
An isolated copy with those tests enabled produced the following warnings:

| Check | Count | Interpretation |
| --- | ---: | --- |
| Silkscreen overlap | 56 | Includes overlapping connector outlines and text/polarity markings; inspect and clean up visible markings. |
| Text height | 48 | Text smaller than the configured 0.8 mm minimum. |
| Missing courtyard | 6 | J301–J304 and SW102/SW103 lack a mechanical clearance boundary. |
| Footprint type mismatch | 7 | SW102/SW103 are tagged through-hole despite SMD pads; five IC footprints contain thermal plated holes. Review assembly classification rather than changing pad types merely to silence a test. |
| Track endpoint off via center | 5 | Connected copper; includes tiny coordinate discrepancies and a partial-annulus +3V3 attachment. |
| Footprint filter mismatch | 81 PCB + 81 ERC | Per-reference local footprint names no longer match inherited symbol filter patterns. These are metadata warnings, not 81 broken nets. |
| Four-way junction | 1 ERC | Schematic readability finding. |
| Single global label | 1 ERC | GND label usage; connectivity remains correct. |

Totals: **122 ordinary DRC warnings, 81 footprint-filter parity warnings,
83 ERC warnings, zero errors and zero unconnected items** in the expanded audit.
Resolve applicable mechanical/assembly/label issues, reconcile local symbol
filters, and document any intentionally accepted checks. The working project's
rule settings were not modified.

## Checks that passed

| Check | Result |
| --- | --- |
| Configured DRC with zone refill and schematic parity | 0 violations, 0 unconnected, 0 parity findings |
| Configured ERC, all reported severities | 0 violations |
| Component side | All 84 footprints on top |
| Routing layers | All 716 track segments on F.Cu/B.Cu; zero inner-layer tracks |
| Inner copper | In1.Cu only +3V3; In2.Cu only GND |
| Routing via centers inside SMD pads | None among 143 routing vias |
| Added routing vias versus revision baseline | 21; minimum conservative copper-to-SMD-pad gap 0.22 mm |
| Netlist versus PCB | All 348 mapped pad instances agree; 362 total pads include mechanical/unnumbered pads |
| Critical connections | USB CC1/CC2 pulldowns, VBUS divider, PA9 sense, PA10 M3_OUT2, PB2 BOOT1 and five-pin SWD verified |
| Requested V4 connector/capacitors | J10 and four bulk capacitors match V4 pad shapes, sizes, spacing and drills; capacitor polarity correct |
| Visual review | Both outer layers, both inner planes, all four schematic sheets and a fresh top 3D render inspected |

The footprints still contain **30 thermal plated holes**: six 0.20 mm holes in
U201 and six 0.33 mm holes in each motor driver. These are footprint thermal pads,
separate from the 143 routing vias, and were not removed or counted as routing
via-in-pad additions. Fabrication must support them.

Only two non-45-degree track segments were found, both tiny +3V3 junction pieces
near (130.5, 101.5) mm, of length 0.206 and 0.304 mm. They pass connectivity and
clearance checks but remain optional routing cleanup. The audit does not prove
that every remaining via is the minimum possible count.

Checks used fresh CLI DRC/ERC runs, an exported schematic netlist, native PCB
pad/track enumeration, and comparison with the sibling V4 project's geometry.
Expanded checks ran against an isolated project copy with ignored rules enabled.

## Release limits

No physical board, oscilloscope measurements, USB compliance tests, motor stall
tests, thermal characterization, or selected-fabricator stackup qualification
were performed. The current stackup is a nominal 1.6 mm four-layer arrangement;
USB impedance and motor-current capacity have not been qualified against a
fabricator's actual construction. The known schematic-versus-firmware M1/M2
index mapping remains documented in the revision notes and must be included
in physical channel testing.

No design fixes or manufacturing regeneration were performed as part of this
review. Address the findings, rerun the checks, and review the resulting release
package before changing fabrication status.
