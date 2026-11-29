# On-board automotive blade fuse — 2026-09-17

Implemented and reviewed in the saved v0.3.1 design. This replaces the earlier external-fuse arrangement.

F201 is a top-side **Keystone 3568 MINI automotive blade fuse holder**, JLCPCB/LCSC **C5249699**. Power now follows **J9 pin 2 → VIN_RAW → F201 → VIN_FUSED → Q201 → VMOTORS**. The motor drivers and buck converter remain downstream of Q201. A fuse insert is selected and installed separately; no amperage has been assigned without load/startup and wiring qualification.

The 16 × 6.74 mm holder fits vertically along the left power area inside the unchanged 75 × 60 mm board outline. Its body center is (128.5, 90.5) mm. The converter core was rotated 90° and moved right as a group, preserving its switch-node copper, main internal routing and inductor/diode relationship. C205 and the input components were adjusted locally to clear existing signals. The power LED stays beside the converter; NRST and its capacitor moved right. Q201 and its controller moved upward to leave a wider path from the input connector to the fuse.

Original footprint IDs, pad patterns and drills are preserved. The 0603 shunts, motor drivers, motor terminals, USB components, SWD connector and J9 have unchanged positions. There are 89 top-side footprints, no bottom components, and no inner-layer routing. In1 remains +3V3 and In2 remains GND; VMOTORS distribution remains on B.Cu.

## Holder verification and sourcing

- Manufacturer drawing: [Keystone MINI fuse-holder catalog, printed page 42 / PDF page 48](https://www.keystone-europe.com/wp-content/uploads/catalog-keystone-europe.pdf). Insulated holder body approximately 16 × 6.73 mm; body height 7.37 mm before allowing for the fuse and replacement access.
- Saved KiCad holder pattern: four 1.78 mm finished holes, 2.78 mm copper pads, on 9.92 × 3.40 mm centers. The drawing gives 0.390 inch / 9.9 mm and 3.4 mm centers with 1.60 mm minimum holes. The stock footprint's long pitch differs from the imperial conversion by 0.014 mm; the larger specified holes provide assembly clearance. Both legs of each contact share its pad number.
- [Keystone lists the holder at 30 A](https://www.keyelco.com/product.cfm/product_id/306). This is a holder rating, not a board-current rating or recommended fuse value. Use an appropriate MINI fuse rated at least 32 V DC, selected from the qualified operating load and the weakest protected wiring/connector/copper path.
- [JLCPCB lists C5249699](https://jlcpcb.com/partdetail/Keystone-3568/C5249699) for through-hole wave soldering. It is in this package's manual-assembly list. [LCSC showed out of stock](https://www.lcsc.com/product-detail/C5249699.html) at the 2026-09-17 check; procurement is unresolved.
- Preserve vertical access for inserting/removing the fuse. Verify enclosure clearance with the actual fuse insert. The on-board fuse protects downstream circuitry; it cannot protect the upstream supply cable from a fault before the PCB fuse.

## Verification

- KiCad 10.0.6 DRC: **0 errors, 0 warnings, 0 unconnected items, 0 schematic parity issues** with all previously ignored warning categories enabled in the verification copy. Checked both refilled zones and the actual saved copper fills.
- ERC: **0 errors and 0 warnings** with the same complete warning coverage. Reviewed the exported protection sheet and PCB top/back images.
- Every physical numbered pad matches the exported schematic netlist, including both sides of F201 and Q201 source/drain direction.
- All original pad positions relative to their footprints, pad sizes, drill sizes and attributes match the baseline. Q201's previously verified TI footprint is unchanged; its board position is now (137.5, 101.15) mm at +90°.
- No new or relocated via drill intersects an SMD pad. No non-45° track segments above the 0.01 mm rounding tolerance. There are 191 routing vias; 18 are newly added and 13 old vias were removed, for a net increase of 5.
- Manufacturing data regenerated from saved CAD: 11 Gerbers, separate PTH/NPTH drills, job file, 71 SMD placements / 40 BOM groups, 11 manual components and 89 total position rows. F201 is excluded from the SMD pick-and-place file and included in the manual list.
- Project manufacturing constraints and the user's main project warning settings were retained. No commit, upload or order was made.

## Remaining qualification

Fuse amperage and procurement, actual enclosure/fuse fit, supply-cable protection, motor/regulator/reverse-polarity/regeneration thermal testing, C208 effective capacitance, shunt sourcing and prior connector/inductor qualifications remain open. This layout does not establish a continuous board-current rating. See the previous electrical review for those inherited qualifications; this change does not replace that testing.

## Saved views and outputs

![Top copper and silkscreen](onboard-fuse-top.png)

![Back copper and silkscreen, viewed through the top](onboard-fuse-back.png)

![Input protection schematic](onboard-fuse-schematic.png)

- [Full schematic PDF](onboard-fuse-schematic.pdf)
- [Native geometry/net audit](onboard-fuse-audit.json)
- [Manufacturing candidate](../../production/v0.3.1-onboard-fuse-2026-09-17/README.md)

Initial layout PCB SHA-256 (before the annotation and link repairs): `d10a0ff66661b53ea3cc7ee03a39165e2705f50e03c0c0780c2db991aac30a0f`.

## Schematic annotation cleanup (2026-09-17)

Replaced the two GND global labels on the input protection sheet with standard power:GND symbols. Changed the new VIN_RAW, VIN_FUSED and VMOTORS global labels to passive style. Native netlist comparison confirms all 323 physical component-pin connections and all 89 component values, footprints and fields are unchanged. ERC and DRC including schematic parity report zero findings. Visually checked both changed sheets. PCB, Gerbers, drills, BOM and placement CSV files are byte-identical to the preceding release.

## Schematic-to-PCB link repair (2026-09-19)

The five new protection footprints (F201, Q201, U202, C208, C209) originally had an incorrect hierarchy prefix in their symbol paths. KiCad dropped those invalid links on save, so Update PCB from Schematic treated them as new components. Repaired the footprint paths from a fresh native schematic netlist and added sheet metadata. All 89 PCB footprints now match their schematic symbol identities, including after a native KiCad load/save cycle. No positions, copper, pads, net assignments or other saved user changes were altered. DRC with all severity categories enabled reports zero violations, zero unconnected items and zero schematic parity issues. The live GUI Update PCB command was not exercised; reopen the corrected saved board before updating.

The new [symbol-link audit](schematic-link-audit-2026-09-19.json) covers an issue the earlier DRC/parity checks missed. The reusable [audit script](audit_schematic_links.py) fails on the original five broken links and passes on the corrected board.

Current PCB SHA-256 after the link repair: `54c4b9b4ca92ac010f41fd57a0db939658c27e4d132651bd41618d90d6082368`.
