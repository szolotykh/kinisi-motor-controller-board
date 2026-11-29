"""KiCad pcbnew API migration. A baseline snapshot permits deterministic iteration."""
from pathlib import Path
import xml.etree.ElementTree as E, shutil
import gc
# KiCad's SWIG type registrations must survive bulk wrapper traversal.
gc.disable()
import pcbnew as p
root=Path(__file__).resolve().parents[2]
source=root/'smart_motor_controller.kicad_pcb'
baseline=root/'docs/v0.3.1/baseline.kicad_pcb'
if not baseline.exists():shutil.copyfile(source,baseline)
b=p.LoadBoard(str(baseline));v4=p.LoadBoard(str(root.parent/'kinisi-motor-controller-board-v4/smart_motor_controller.kicad_pcb'))
templates={f.GetReference():f for f in v4.GetFootprints()}
n=E.parse(root/'docs/v0.3.1/revision-netlist.xml')
components={c.attrib['ref']:c for c in n.findall('./components/comp')}
netmap={(x.attrib['ref'],x.attrib['pin']):net.attrib['name'] for net in n.findall('./nets/net') for x in net}
nets={str(x.GetNetname()):x for x in b.GetNetInfo().NetsByNetcode().values()}
def net(name):
    if name not in nets:
        x=p.NETINFO_ITEM(b,name);b.Add(x);nets[name]=x
    return nets[name]
def pt(v):return (p.ToMM(v.x),p.ToMM(v.y))
def vec(xy):return p.VECTOR2I(p.FromMM(xy[0]),p.FromMM(xy[1]))
def track(name,points,layer=p.F_Cu,width=.25):
    for a,z in zip(points,points[1:]):
        if a==z:continue
        t=p.PCB_TRACK(b);t.SetStart(vec(a));t.SetEnd(vec(z));t.SetLayer(layer);t.SetWidth(p.FromMM(width));t.SetNet(net(name));b.Add(t)
def via(name,xy,diam=.65,drill=.3):
    v=p.PCB_VIA(b);v.SetPosition(vec(xy));v.SetWidth(p.FromMM(diam));v.SetDrill(p.FromMM(drill));v.SetViaType(p.VIATYPE_THROUGH);v.SetLayerPair(p.F_Cu,p.B_Cu);v.SetNet(net(name));b.Add(v)
def sync(f,ref):
    c=components[ref];f.SetReference(ref);f.SetValue(c.findtext('value'));f.SetFPID(p.LIB_ID(*c.findtext('footprint').split(':',1)))
    path=p.KIID_PATH()
    for u in (c.find('sheetpath').attrib['tstamps']+c.findtext('tstamps')).split('/'):
        if u:path.push_back(p.KIID(u))
    f.SetPath(path)
    for field in c.findall('./fields/field'):
        name=field.attrib['name']
        if name not in ('Footprint','Value','Reference'):f.SetField(name,field.text or '')
    for pad in f.Pads():
        key=(ref,pad.GetNumber())
        if key in netmap:pad.SetNet(net(netmap[key]))
        elif pad.GetNumber():raise ValueError(key)
    f.Reference().SetTextSize(vec((.8,.8)));f.Reference().SetTextThickness(p.FromMM(.12))
    for field in f.GetFields():
        if field.GetName()!='Reference':field.SetVisible(False)
    return f
def replace(ref,template,pos,angle):
    old=b.FindFootprintByReference(ref)
    f=p.FOOTPRINT(template);f.SetParent(b);f.SetReference(ref)
    f.ResetUuid()
    for item in list(f.Pads())+list(f.GraphicalItems())+list(f.GetFields()):item.ResetUuid()
    f.SetOrientationDegrees(angle);f.SetPosition(vec(pos));sync(f,ref)
    if old:b.RemoveNative(old)
    b.Add(f);return f
# Remove obsolete connector fanout in its immediate vicinity. Retain downstream USB path.
for t in list(b.GetTracks()):
    points=[pt(t.GetStart()),pt(t.GetEnd())]
    if t.GetNetname() in ['USB_CONN_D+','USB_CONN_D-'] or any(x<130.7 and 66<y<76 for x,y in points):b.RemoveNative(t)
    elif t.GetNetname()=='+5V' and all(y<73 for x,y in points):b.RemoveNative(t)
    elif t.GetNetname()=='GND' and any(131<x<133.2 and 70.85<y<71.0 for x,y in points):b.RemoveNative(t)
    elif t.GetNetname()=='+5V' and pt(t.GetStart())==(134.2,72.7):b.RemoveNative(t)
# USB-C connector faces out through the original left board edge.
j=replace('J10',templates['J501'],(126.65,71.1),-90)
# Preserve U3, series resistors and test point placement; update sheet identities and fields.
for ref in ['U3','R103','R104','TP2']:sync(b.FindFootprintByReference(ref),ref)
tp=b.FindFootprintByReference('TP2');tp.SetPosition(vec((134.0,64.5)))
track('GND',[(133.15,70.9),(134.1,70.9)],width=.25);via('GND',(134.1,70.9))
# Capacitor terminals retain their original power-net identities with through vias at old pads.
for ref in ['C302','C304','C306','C308']:
    old=b.FindFootprintByReference(ref);oldpads={x.GetNumber():pt(x.GetPosition()) for x in old.Pads()}
    pos=pt(old.GetPosition());f=replace(ref,templates['C323'],(pos[0],pos[1]+1),-90)
    f.Reference().SetPosition(vec((pos[0]-3.6,pos[1]+1)));f.Reference().SetTextAngle(p.EDA_ANGLE(90,p.DEGREES_T))
    for pad in f.Pads():
        xy=oldpads[pad.GetNumber()];name=pad.GetNetname()
        track(name,[pt(pad.GetPosition()),xy],width=1)
        if name=='GND':via(name,xy,.8,.4)
# Make room for the taller SMD capacitor land patterns by shifting nearby ceramics.
for ref in ['C301','C303','C305','C307']:
    f=b.FindFootprintByReference(ref);x,y=pt(f.GetPosition());f.SetPosition(vec((x-({'C303':3.2,'C305':3,'C307':3}.get(ref,1.5)),y-1.5)))
    f.Reference().SetPosition(vec((pt(f.GetPosition())[0],pt(f.GetPosition())[1]-1.6)));f.Reference().SetTextAngle(p.EDA_ANGLE(0,p.DEGREES_T))
# Added CC and VBUS resistors. Values and pad nets derive from the KiCad-exported netlist.
lib=root/'docs/v0.3.1'
res=templates['R506']
placements={'R105':((132.0,67.7),90),'R106':((132.0,75.0),90),'R107':((137.0,64.6),0),'R108':((137.8,66.5),0),'R109':((170.425,78.2),0)}
for ref,(pos,angle) in placements.items():
    f=replace(ref,res,pos,angle)
    f.Flip(f.GetPosition(),False)
    f.Reference().SetPosition(vec((pos[0],pos[1]-1.4)))
    f.Reference().SetTextAngle(p.EDA_ANGLE(0,p.DEGREES_T))
# PA9 disconnect and PA10 reroute to the retained motor trace.
u=b.FindFootprintByReference('U2'); pads={x.GetNumber():x for x in u.Pads()}
for t in list(b.GetTracks()):
    if t.GetNetname()=='M3_OUT2' and pt(t.GetStart())==(175.175,73.75):b.RemoveNative(t)
for num in ('42','43','28'):pads[num].SetNet(net(netmap['U2',num]))
track('M3_OUT2',[(175.175,73.25),(176.8,73.25),(177.3,73.75),(182.25,73.75)],width=.25)
via('GND',(126.5,70.0))
for item in b.GetDrawings():
    if isinstance(item,p.PCB_TEXT):
        if 'V0.3' in item.GetText():item.SetText(item.GetText().replace('V0.3','V0.3.1'))
# Save intermediate placement to inspect and finish the short fanouts.
b.BuildConnectivity();p.SaveBoard(str(source),b)
for ref in ['J10','R105','R106','R107','R108','R109']:
    f=b.FindFootprintByReference(ref);print(ref,[(x.GetNumber(),pt(x.GetPosition()),x.GetNetname()) for x in f.Pads()])
