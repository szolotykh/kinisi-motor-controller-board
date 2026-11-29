# Project 3D models

`CONN-TH_XT30UPB-M.step` was copied unchanged from the sibling V4 project
for the existing J9 AMASS XT30UPB-M connector. Its board and local footprint
assignment use the same 2.5 mm X origin offset as V4. It replaces a broken
legacy WRL reference; no connector copper or drill geometry changed.

`SW-SMD_L4.0-W2.9-LS4.8-1.step` was copied unchanged from V4 for the
Diptronics MPTFP2-V-T/R switches SW102 and SW103. Q201 uses KiCad's
`DFN-8-1EP_6x5mm_P1.27mm_EP4x4mm.step` as a representative 6 x 5 mm
package model; it is not a manufacturer-specific CSD18540Q5B body model.

L201 uses KiCad's `L_Panasonic_PCC-M0530M.step` as a representative
5.5 x 5.0 x 3.0 mm inductor body. The fitted YJYCOIN YSPI0530-100M is
specified as 5.4 x 5.2 x 3.0 mm maximum; this is a visual stand-in,
not a manufacturer-specific model. Electrical pads and placement are unchanged.

U202 uses KiCad's `TSOT-23-8.step` as a representative model for the
TI LM74500-Q1 DDF 8-pin SOT-23-THIN package (2.9 x 1.6 mm body,
1.1 mm maximum height). It replaces a reference to a missing STEP file;
footprint pads, placement, and copper are unchanged.
