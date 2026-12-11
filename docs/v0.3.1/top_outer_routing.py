"""Rebuild v0.3.1 additions: top assembly and outer-layer routing only."""
from pathlib import Path
import pcbnew as p
root=Path(__file__).resolve().parents[2]
source=Path(__file__).with_name('route_pcb.py').read_text().split("fanout('B7'")[0]
source=source.replace('allowed=(0,1,2)','allowed=(0,1)')
source=source.replace("    vm,_,_=mask(items,name,bounds,step,.3+.005);vm=np.any(vm,axis=0)","""    vm,_,_=mask(items,name,bounds,step,.3+.04);vm=np.any(vm,axis=0)
    lands=[(kind,'__LAND__',ls,a,z,*rest) for kind,net,ls,a,z,*rest in items if kind=='pad']
    pm,_,_=mask(lands,name,bounds,step,.3);vm|=np.any(pm,axis=0)""")
source=source.replace('        if net==name:continue','        if net==name:continue\n        clearance=(.27 if kind==\'pad\' and not net else .21)+radius')
exec(source)
project=root/'smart_motor_controller.kicad_pro';pro=project.read_bytes()
baseline=p.LoadBoard(str(root/'docs/v0.3.1/baseline.kicad_pcb'))
old={t.m_Uuid.AsString() for t in baseline.GetTracks()}
for t in list(b.GetTracks()):
    if t.m_Uuid.AsString() not in old and t.GetNetname()!='M3_OUT2':b.RemoveNative(t)
placements={'R105':(133,67),'R106':(131,78),'R107':(137,64),'R108':(138,67),'R109':(178,82)}
for ref in placements:
    f=b.FindFootprintByReference(ref)
    if f.IsFlipped():f.Flip(f.GetPosition(),False)
    f.SetOrientationDegrees(0);f.SetPosition(vec((0,0)))
for ref,preferred in placements.items():
    f=b.FindFootprintByReference(ref);items=shape_items();step=.05
    bounds=(preferred[0]-4,preferred[1]-4,preferred[0]+4,preferred[1]+4)
    grids={n:mask(items,n,bounds,step,.6)[0][0] for n in [x.GetNetname() for x in f.Pads()]}
    candidates=[(preferred[0]+dx*.25,preferred[1]+dy*.25) for dx in range(-12,13) for dy in range(-12,13)]
    candidates.sort(key=lambda a:math.dist(a,preferred))
    for pos in candidates:
        if ref!='R109' and pos[0]<132 and pos[1]<77:continue
        f.SetPosition(vec(pos))
        if all(not grids[q.GetNetname()][round((pt(q.GetPosition())[1]-bounds[1])/step),round((pt(q.GetPosition())[0]-bounds[0])/step)] for q in f.Pads()):break
    else:raise RuntimeError('No placement '+ref)
    print('Placed',ref,pos,flush=True)
    f.Reference().SetPosition(vec((pos[0],pos[1]-1.3)));f.Reference().SetTextAngle(p.EDA_ANGLE(0,p.DEGREES_T))
def trace(name,points,layer=p.F_Cu,width=.2):
    for a,z in zip(points,points[1:]):
        t=p.PCB_TRACK(b);t.SetStart(vec(a));t.SetEnd(vec(z));t.SetWidth(p.FromMM(width));t.SetLayer(layer);t.SetNet(b.FindNet(name));b.Add(t)
def via(name,pos,diam=.6):
    v=p.PCB_VIA(b);v.SetPosition(vec(pos));v.SetWidth(p.FromMM(diam));v.SetDrill(p.FromMM(.3));v.SetViaType(p.VIATYPE_THROUGH);v.SetLayerPair(p.F_Cu,p.B_Cu);v.SetNet(b.FindNet(name));b.Add(v)
via('GND',(134.2,70.9));trace('GND',[pt(pad('U3','2').GetPosition()),(134.2,70.9)])
# Four explicit USB vias join the reversed USB-C contacts on the bottom layer.
fanout('B7',[(130.33,70.35),(131.3,70.35),(131.6,70.05)])
fanout('A6',[(130.33,70.85),(132.0,70.85)])
fanout('A7',[(130.33,71.35),(131.4,71.35),(131.7,71.65)])
fanout('B6',[(130.33,71.85),(131.0,71.85),(131.75,72.6),(132.1,72.6)])
route('USB_CONN_D-',(131.6,70.05),(131.7,71.65),1,1,allowed=(1,))
route('USB_CONN_D+',(132.0,70.85),(132.1,72.6),1,1,allowed=(1,))
route('USB_CONN_D-',(131.6,70.05),(133.15,69.95),0,0,allowed=(0,))
route('USB_CONN_D+',(132.1,72.6),(133.15,71.85),0,0,allowed=(0,))
for args in [('J10','A5','R105','1'),('J10','B5','R106','1'),('J10','A4','J10','A9'),('J10','A4','TP2','1'),('R107','2','TP2','1'),('R107','1','R108','2'),('TP2','1','U3','5')]:link(*args,allowed=(0,1))
route('+5V',pt(pad('TP2','1').GetPosition()),(124.9,82.0),width=.4,allowed=(0,1))
# PA9 and BOOT1 may cross the bottom signal layer; the inner planes are untouched.
link('R108','2','U2','42',margin=18)
link('R109','2','U2','28',margin=10)
for ref in ['C302','C304','C306','C308']:
    pos=pt(b.FindFootprintByReference(ref).GetPosition());x=pos[0]
    trace('VMOTORS',[pt(pad(ref,'1').GetPosition()),(x,98.1)],width=1)
    where=(x-1.6,101.3);via('GND',where,.8);trace('GND',[pt(pad(ref,'2').GetPosition()),where],width=1)
for ref in ['C301','C303','C305','C307']:
    for num in ['1','2']:
        pp=pad(ref,num)
        if pp.GetNetname()=='GND':continue
        a=pt(pp.GetPosition());shift={'C303':3.2,'C305':3,'C307':3}.get(ref,1.5)
        route(str(pp.GetNetname()),a,(a[0]+shift,a[1]+1.5),width=.4)
b.BuildConnectivity();p.ZONE_FILLER(b).Fill(b.Zones());p.SaveBoard(str(root/'smart_motor_controller.kicad_pcb'),b);project.write_bytes(pro)
