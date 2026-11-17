# Fixed current limit with an 0805 shunt

The v0.3.1 design uses one 0.1 ohm shunt and a separate two-resistor VREF
divider per DRV8870. This replaces the 0.22 ohm 0508 selection, whose available
quantity was insufficient for five boards. The previous design and manufacturing
package are preserved in checkpoint commit `e64764f`.

## Selected components

| Function | References | Value / rating | Package | Manufacturer part | JLCPCB |
|---|---|---|---|---|---|
| ISEN to GND | R301-R304 | 0.1 ohm, 0.5 W, 1% | 0805 | Panasonic ERJ-6DSFR10V | C2074770 |
| +3V3 to VREF | R305, R307, R309, R311 | 1.2 kohm, 0.1 W, 1% | 0603 | UNI-ROYAL 0603WAF1201T5E | C22765 |
| VREF to GND | R306, R308, R310, R312 | 1 kohm, 0.1 W, 1% | 0603 | UNI-ROYAL 0603WAF1001T5E | C21190 |

Each channel has its own divider. R305/R306 serve U301 (M0), R309/R310 serve
U303 (M1), R307/R308 serve U302 (M2), and R311/R312 serve U304 (M3).
The motor connector mapping and firmware connections are unchanged.

## Current and power

TI DRV8870 section 7.3.3, Equation 1 gives the nominal threshold:

```
VREF = V3V3 * 1000 / (1200 + 1000) = V3V3 / 2.2
ITRIP = VREF / (10 * RISEN)
```

With RISEN = 0.1 ohm, ITRIP is 1.500 A at a 3.300 V rail, or approximately
1.465 A at the regulator's calculated 3.224 V setpoint. Measure the actual
rail, VREF and current on the assembled board. Each divider draws about
1.5 mA at 3.3 V; four dividers add about 6 mA to that rail.

At 1.5 A RMS through the shunt, dissipation is 0.225 W, or 45% of its
nominal 0.5 W rating. The divider resistors dissipate only about 2.7 mW
(top) and 2.25 mW (bottom) each at 3.3 V. Manufacturer thermal derating
still applies to all parts.

This is a nominal current-regulation setting, not a guaranteed 1.5 A ceiling
or a qualified continuous board rating. Divider and shunt tolerances, rail
accuracy, driver gain and switching behavior affect the actual trip current.
The datasheet's tabulated gain bounds use VREF = 2.5 V; do not present them as
guaranteed bounds at this design's approximately 1.5 V VREF. Thermal shutdown
margin must be verified on all channels under the intended enclosure and
ambient conditions. Changing the divider does not establish that margin.

## Layout and manufacturing

`Kinisi_Board:R_Shunt_Panasonic_ERJ6D_0805` uses 1.10 x 1.40 mm pads with a
1.00 mm inner gap and 3.20 mm total span, within Panasonic's general 0805
land-pattern ranges (a = 1.0-1.4, b = 3.2-3.8, c = 0.9-1.4 mm). The body is
2.0 x 1.25 mm. The generic KiCad 0805 STEP model represents its package;
it is not a manufacturer-specific mechanical model.

The dividers use the standard KiCad 0603 geometry stored in the project-local
`R_VREF_0603_1608Metric` footprint. They sit immediately beside each driver's
VREF pin, with routing on F.Cu. Existing driver, shunt and other component
anchors stay fixed. The ISEN and GND stubs meet the resized shunt pads.
The direct +3V3-to-VREF stubs are replaced by divider connections; the four
existing +3V3 vias are moved locally. Nearby ground stitching is rearranged,
with two displaced stitching vias removed. No new vias or via-in-pad joints
are introduced; all driver thermal-pad vias remain unchanged. The inner
planes and motor-output connections are preserved, and zones are refilled.
C101, C302 and shunt reference labels are repositioned for clearance.

Each shunt now has one centered GND via (0.4 mm drill, 0.8 mm copper diameter)
connected by a straight 0.8 mm front-layer trace. The two outer vias and their
stubs were removed from each shunt on 2026-11-17. The front GND pour and driver
thermal-pad vias are retained. Physical thermal qualification remains required.


The generator publishes 42 BOM groups and 79 SMD placements, including the
eight new divider resistors. Existing JLCPCB rotation and position corrections
are retained. KiCad 10.0.6 DRC, ERC and schematic parity pass with the existing
9 DRC and 3 ERC check exclusions unchanged. PCB and schematic exports are
visually reviewed; this does not replace JLCPCB placement-preview review or
physical qualification.

## Procurement snapshot

JLCPCB's public component-detail service reported the following on 2026-11-14:

| Part | Listed stock | Required for five boards, before assembly allowance |
|---|---:|---:|
| C2074770 | 9,234 | 20 |
| C22765 | 2,026,377 | 20 |
| C21190 | 27,134,977 | 20 |

All three were listed for SMD assembly. Stock is not reserved; confirm allocation
in the actual order. This check covers the three selected resistor types, not
the entire board BOM.

## Sources

- [TI DRV8870, sections 7.3.3 and 8.2.2.3](https://www.ti.com/lit/ds/symlink/drv8870.pdf)
- [Panasonic ERJ6DSFR10V specifications](https://industrial.panasonic.com/ww/products/pt/current-sensing-chip-resistors/models/ERJ6DSFR10V)
- [Panasonic land-pattern drawing, page 1](https://industrial.panasonic.com/cdbs/www-data/pdf/RDM0000/DMM0000COL17.pdf)
- [JLCPCB C2074770](https://jlcpcb.com/partdetail/C2074770)
- [JLCPCB C22765](https://jlcpcb.com/partdetail/C22765)
- [JLCPCB C21190](https://jlcpcb.com/partdetail/C21190)
