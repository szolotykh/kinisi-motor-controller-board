# Power-area layout refinement - 2026-09-19

Updated the committed `6f51f28` layout to remove the MOSFET gate trace from the back-layer VMOTORS region and move the fuse nearer the supply connector. These changes are not yet committed.

- F201 moved down 5 mm, from footprint origin (126.8, 95.46) to (126.8, 100.46) mm. The holder body center is now (128.5, 95.5) mm. Its four holes, pad pattern and part selection are unchanged.
- Buck core, input diode/capacitor and +3V3 test point moved up 1.5 mm. Internal switch-node, bootstrap, compensation and feedback routing moved with the group. C205 was repositioned and rotated locally to clear the existing reset route; NRST components and routing are unchanged.
- Power LED D101 and R102 moved up 2.3 mm and remain next to the converter. Q201 moved up 2.5 mm. U202 rotated 180 degrees; C208/C209 moved locally to permit a direct front-layer gate connection.
- The entire Q201 gate route is on F.Cu, using horizontal/45-degree segments and zero vias. The former gate trace and both gate vias no longer cut across VMOTORS on B.Cu.
- USB_SENSE was routed around the converter thermal pads on B.Cu. Its pins, divider, USB differential pair and schematic assignments are unchanged. BACK_IN and the fuse input/output copper were adjusted for the new positions.

## Verification

KiCad DRC with all warning categories enabled: zero violations, zero unconnected items and zero schematic parity issues. Both saved and refilled copper were checked. ERC: zero violations. All 89 footprint-to-symbol links match. All numbered PCB pads match the schematic nets; all original footprint pad/drill geometry is preserved. No new or moved routing-via drill intersects an SMD pad. All tracks are horizontal, vertical or 45 degrees within 0.01 mm rounding tolerance. The board has 188 routing vias, three fewer than the committed baseline.

All components remain on the front. In1.Cu remains +3V3 and In2.Cu remains GND, with no inner-layer routing. Motor components/connectors, 0603 shunts, USB components, MCU, SWD and board outline retain their placement/geometry. Reviewed native top/back copper exports and the power-area detail.

Manufacturing files were regenerated: 71 SMD positions, 40 BOM groups, 11 manual components and 89 total positions. F201 remains manual assembly. The schematic, component selections, libraries and main project settings are unchanged. Fuse amperage, sourcing and physical electrical/thermal qualification remain open; this is a prototype layout, not production approval.

- [Layout/net/geometry audit](power-layout-audit.json)
- [Schematic identity audit](power-layout-schematic-links.json)
- [DRC](power-layout-drc.json) and [ERC](power-layout-erc.json)
- [Manufacturing candidate](../../production/v0.3.1-power-layout-2026-09-19/README.md)

![Power-area top copper](power-layout-detail.png)

![Back copper viewed through the top](power-layout-back.png)

PCB SHA-256: `3a389e13ae9a2df7a9532fdbfa521d4369ba2608549f214d7ee165e7d2fb7a5e`.

## SWD pin-label correction

Added the missing NRST label beside J104 pin 4 on both F.Silkscreen and B.Silkscreen, matching the existing pin-label style. Visually checked top and back exports; full-category DRC reports zero findings. Structural comparison confirms only two board text objects were added, with all copper, pads, footprints and existing text unchanged. Manufacturing files refreshed.

## Subsequent XT30 orientation update

J9 was subsequently rotated 180 degrees in place. Positive is now left, toward the fuse; GND is right in the top view. The full-board images linked above reflect this updated orientation; the audit/hash above describe the earlier power-area step. See the [XT30 review](xt30-rotation-review-2026-09-19.md) for the current board hash and orientation checks.

## Subsequent capacitor placement correction

See the [capacitor placement review](capacitor-placement-review-2026-09-19.md) for the latest saved board. The full-board/detail images and DRC have been refreshed. Earlier hashes and stage-specific audits above describe their historical layout steps.
