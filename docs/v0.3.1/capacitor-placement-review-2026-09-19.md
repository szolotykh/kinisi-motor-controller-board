# Capacitor placement review - 2026-09-19

C208 moved down 1.0 mm toward U202. Its SOURCE and VCAP connections now run directly to U202 on the front layer, without vias. The capacitor remains laterally separated from Q201, following [TI's LM74500-Q1 layout guidance](https://www.ti.com/lit/ds/symlink/lm74500-q1.pdf) to keep the charge-pump capacitor away from the MOSFET's heat.

C209 moved up 0.5 mm toward U202, with a direct front-layer supply connection. Its ground via moved with it. No new vias were added. Only these two components changed position in this step; all values, footprints and schematic connections are unchanged.

Moved C206, C207, C208, C209, C301 and C302 reference labels beside their respective components. Adjusted the adjacent U202 and R102 labels for clearance. Reviewed the exported copper and silkscreen image below.

Full-category DRC and schematic parity, including a separate check of the saved copper fill, report zero findings and zero unconnected items. All 89 schematic links match. The native geometry/net audit confirms unchanged local footprint and drill geometry, correct pad nets, no new vias, no changed via holes inside SMD pads, no bottom components and no inner-layer tracks. The +3V3/GND planes are preserved. ERC is carried forward because the schematics are byte-identical to the baseline.

The earlier buck/fuse grouping, front-layer gate route, SWD NRST labels and XT30 rotation are preserved. Gerbers, drills, placement files and the current manufacturing ZIP were regenerated from the saved PCB. Changes remain uncommitted. Existing sourcing and hardware qualification items remain open.

- [Placement/net audit](capacitor-placement-audit.json)
- [Latest DRC](power-layout-drc.json)
- [Earlier XT30 review](xt30-rotation-review-2026-09-19.md) (historical stage)
- [Manufacturing candidate](../../production/v0.3.1-power-layout-2026-09-19/README.md)

![Corrected capacitor placement and labels](capacitor-placement-detail.png)

PCB SHA-256: `6aee3deadb903132afc6a86db6d54edfeb35e62aac909dea76b93b802a8e0908`.
