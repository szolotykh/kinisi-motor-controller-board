"""Run with KiCad's Python after exporting revision-netlist.xml."""
from pathlib import Path
import json, math, xml.etree.ElementTree as E
import pcbnew as p
root=Path(__file__).resolve().parents[2]
out=Path(__file__).resolve().parent
def nets(name):
    return {(x.get('ref'),x.get('pin')):n.get('name') for n in E.parse(out/name).findall('./nets/net') for x in n}
old=nets('baseline-netlist.xml');new=nets('revision-netlist.xml')
exceptions={('U2','42'),('U2','43'),('U2','28')}
for key,value in old.items():
    if key[0]!='J10' and key not in exceptions:assert new.get(key)==value,(key,value,new.get(key))
expected={('U2','42'):'USB_SENSE',('U2','43'):'M3_OUT2',('U2','28'):'BOOT1',('U2','41'):'M3_OUT1',('U2','44'):'USB_D-',('U2','45'):'USB_D+',('R107','2'):'+5V',('R107','1'):'USB_SENSE',('R108','2'):'USB_SENSE',('R108','1'):'GND',('R109','2'):'BOOT1',('R109','1'):'GND'}
for key,value in expected.items():assert new[key]==value,(key,new[key])
for ref,pin,net in [('R105','1','Net-(J10-CC1)'),('R106','1','Net-(J10-CC2)'),('R105','2','GND'),('R106','2','GND')]:assert new[ref,pin]==net
b=p.LoadBoard(str(root/'smart_motor_controller.kicad_pcb'))
checked=0
for f in b.GetFootprints():
    for pad in f.Pads():
        key=(f.GetReference(),pad.GetNumber())
        if key in new:assert pad.GetNetname()==new[key],(key,pad.GetNetname(),new[key]);checked+=1
v4=p.LoadBoard(str(root.parent/'kinisi-motor-controller-board-v4/smart_motor_controller.kicad_pcb'))
def geometry(f):
    # Rotation/translation invariant pad geometry; includes duplicate shell pads and NPTH.
    pads=list(f.Pads()); result=[]
    for a in pads:
        distances=sorted(round(math.hypot(a.GetPosition().x-z.GetPosition().x,a.GetPosition().y-z.GetPosition().y)/1e6,5) for z in pads)
        result.append((a.GetNumber(),a.GetShape(),a.GetSize().x,a.GetSize().y,a.GetDrillSize().x,a.GetDrillSize().y,distances))
    return sorted(result)
for target,source in [('J10','J501'),('C302','C323'),('C304','C323'),('C306','C323'),('C308','C323')]:
    assert geometry(b.FindFootprintByReference(target))==geometry(v4.FindFootprintByReference(source)),target
for ref in ['C302','C304','C306','C308']:
    assert new[ref,'1']=='VMOTORS' and new[ref,'2']=='GND'
d=json.loads((out/'revision-drc.json').read_text())
assert not d['unconnected_items']
result={'result':'PASS','pcb_pads_checked':checked,'unchanged_existing_nodes':'All except replaced J10 and U2 pads 28/42/43','expected_pin_migration':'PASS','capacitor_polarity':'PASS','exact_V4_pad_geometry':'PASS','unconnected_items':0,'limitation':'This checks connectivity and geometry, not fabrication approval, USB signal integrity, or hardware behavior.'}
(out/'connectivity-audit.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2))
