# Q201 MOSFET footprint verification

Result: PASS. Read-only review of the saved library footprint, PCB instance and assembly CSV. No CAD or manufacturing changes were necessary.

Primary reference: [TI CSD18540Q5B datasheet SLPS488B](https://www.ti.com/lit/ds/symlink/csd18540q5b.pdf), page 1 pinout, page 8 mechanical drawing, page 9 recommended copper and stencil. The PDF drawings were visually inspected; extracted PDF text scrambles the pinout and was not used to determine pin numbering.

| Check | Saved design |
| --- | --- |
| Device/package | CSD18540Q5B, SON 5 × 6 mm, JLCPCB C86513 |
| Source | Pins 1, 2, 3 connected to VIN_FUSED |
| Gate | Pin 4 connected to U202 GATE net |
| Drain | Physical pins 5–8 and exposed drain represented by common pad 5, connected to VMOTORS |
| Terminal copper | 1.372 × 0.710 mm, 1.270 mm pitch |
| Drain copper envelope | 4.440 × 4.520 mm; 0.590 mm notches; 0.560 mm vertical gaps |
| Source-to-drain copper gap | 1.100 mm |
| Central stencil | Eight 1.294 × 0.746 mm apertures; gaps 0.350 mm horizontally and 0.300 mm vertically |
| Terminal stencil | Four 0.766 × 0.508 mm drain apertures; four 1.072 × 0.562 mm source/gate apertures |
| Orientation | Library pin 1 upper left; actual top-side placement +90°, matching assembly CSV |
| Via holes | None intersect Q201 copper; nearest drill edge is 0.316 mm outside a pad |
| Courtyard | 7.5 × 5.7 mm, enclosing copper and the maximum 6.1 × 5.1 mm body |

The page 9 land drawing is rotated 180° relative to the page 1 top view. The saved library accounts for that rotation; on the board, source pins run along the bottom, gate is at the bottom right, and drain faces upward. All 25 saved pad/aperture primitives were compared with dimensions transcribed from TI, and their transformed positions were checked against the actual PCB.

TI's rounded stencil dimension chain totals 6.587 mm versus its labelled 6.586 mm overall width. The footprint preserves the individual dimensions, a 1 µm rounding difference. The F.Fab outline is conservatively 6.2 × 5.2 mm rather than the nominal body size; this does not change copper or stencil.

This verifies footprint geometry and electrical mapping. It does not replace the assembler's placement preview or thermal testing of the finished protection circuit.

![Saved footprint and placement](mosfet-footprint-verification.png)

Machine-readable measurements and source hashes: [verification JSON](mosfet-footprint-verification.json).

PCB SHA-256: `04771efd1f57f1c2b45af0dd9036f47bcc5932eafbf5d73e0fceba9cd8623b54`.
Footprint SHA-256: `c1114c4bbb3a3bb986627aba3ef806f9a155b7bae834dc9c1c725f183087b8ee`.
