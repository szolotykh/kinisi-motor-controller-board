# XT30 input connector rotation - 2026-09-19

Rotated J9 by 180 degrees around its body center (139.5, 111.5) mm. It did not need to move sideways. Both holes remain at (137, 111.5) and (142, 111.5) mm.

Viewed from the component side with USB to the left:

- Left: pin 2, VIN_RAW, positive, closer to F201.
- Right: pin 1, GND, negative.

Shortened the front-layer VIN_RAW copper region by removing its former extension to the right-hand pin. Moved the front/back negative labels and added/aligned the positive labels above their corresponding pins. Kept the keyed footprint outline consistent with the rotation. Pad numbering and electrical polarity are unchanged; the pins have exchanged physical sides. No schematic changes were necessary.

Verification: full-category DRC, saved copper and schematic parity report zero violations and zero unconnected items. All 89 symbol links match. The native net/geometry audit confirms every numbered pad's net, original local pad/drill geometry and hole locations. J9 is the only footprint whose placement/orientation changed during this step. No new vias; no inner-layer signal routing. Reviewed the exported top/back polarity labels and connector region. Earlier buck/fuse layout and SWD NRST-label changes are preserved.

Regenerated Gerbers, drills, placement CSVs and the current manufacturing ZIP. Fuse amperage and hardware/sourcing qualification remain open. This change is saved but uncommitted.

- [Native audit](xt30-rotation-audit.json)
- [Earlier power-area review](power-layout-review-2026-09-19.md)
- [Current manufacturing files](../../production/v0.3.1-power-layout-2026-09-19/README.md)

![Top-side polarity](xt30-rotated-top.png)

![Back copper viewed through the top](xt30-rotated-back.png)

PCB SHA-256: `9d94c9fce789e86cc2249da62916f9977c2401285d9a7252645b7a55c8f856f6`.
