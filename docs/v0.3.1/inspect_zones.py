import pcbnew as p
b=p.LoadBoard('smart_motor_controller.kicad_pcb')
nodes=[t.GetPosition() for t in b.GetTracks() if isinstance(t,p.PCB_VIA) and t.GetNetname()=='GND']
nodes += [x.GetPosition() for f in b.GetFootprints() for x in f.Pads() if x.GetNetname()=='GND' and x.GetAttribute()==p.PAD_ATTRIB_PTH]
for z in b.Zones():
    if z.GetNetname()!='GND':continue
    for l in [p.F_Cu,p.B_Cu,p.In1_Cu,p.In2_Cu]:
        if not z.IsOnLayer(l):continue
        poly=z.GetFilledPolysList(l)
        for i in range(poly.OutlineCount()):
            outline=poly.COutline(i);box=outline.BBox()
            count=sum(outline.PointInside(v,0,True) for v in nodes)
            print(l,i,'bbox',p.ToMM(box.GetPosition()),p.ToMM(box.GetSize()),'area',outline.Area()/1e12,'vias',count)
