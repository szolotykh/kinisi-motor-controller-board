# Layout checkpoint - 2026-09-19

This checkpoint includes the buck/fuse grouping, front-layer MOSFET gate connection, XT30 rotation, SWD NRST labels and C208/C209 placement corrections. It also preserves the user's subsequent position changes to 3.3V201, D101, R102 and R109 and associated routing/silkscreen changes. No schematic, component values, library footprints or project rules changed.

Pre-commit validation: full-category refilled and saved-fill DRC report zero findings, zero unconnected items and zero schematic parity issues. Fresh ERC reports zero findings. All 89 footprint-to-symbol links and pad nets match. All components remain on top; In1.Cu is +3V3, In2.Cu is GND, with no inner-layer tracks. Original local pad/drill geometry is preserved. There are 188 routing vias; eight via objects have new identities relative to the capacitor-placement snapshot, with no net increase and no changed via drill overlapping an SMD pad.

Gerbers, drills, placement CSVs and the manufacturing archive were regenerated from this exact saved board. Package hashes are recorded in the [manifest](../../production/v0.3.1-power-layout-2026-09-19/manifest.json). Earlier layout reviews and images describe their dated stages. A whole-board review follows this checkpoint.

This is a prototype candidate: fuse insert rating, procurement, enclosure fit, effective C208 capacitance and electrical/thermal qualification remain open. Earlier shunt, connector and inductor qualification items remain open.

- [Layout audit](committed-layout-audit.json)
- [Manufacturing candidate](../../production/v0.3.1-power-layout-2026-09-19/README.md)

![Component-side copper](committed-layout-top.png)

![Back copper viewed through the top](committed-layout-back.png)

PCB SHA-256: `91769579a08cb9e39921c0124a0b7da173320d73b1cd968bd95418d0bb5de12c`.
