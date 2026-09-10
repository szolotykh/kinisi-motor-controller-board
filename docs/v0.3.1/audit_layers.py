"""Assembly-side, reserved-plane, and added-via-purpose audit."""
from pathlib import Path
import json,collections
import pcbnew as p
root=Path(__file__).resolve().parents[2]
b=p.LoadBoard(str(root/'smart_motor_controller.kicad_pcb'))
old=p.LoadBoard(str(root/'docs/v0.3.1/baseline.kicad_pcb'))
ids={t.m_Uuid.AsString() for t in old.GetTracks()}
bottom=[f.GetReference() for f in b.GetFootprints() if f.IsFlipped()]
inner=[t.m_Uuid.AsString() for t in b.GetTracks() if not isinstance(t,p.PCB_VIA) and t.GetLayer() not in (p.F_Cu,p.B_Cu)]
planes={b.GetLayerName(l):sorted({z.GetNetname() for z in b.Zones() if z.IsOnLayer(l)}) for l in (p.In1_Cu,p.In2_Cu)}
assert not bottom,bottom
assert not inner,inner
assert planes=={'In1.Cu':['+3V3'],'In2.Cu':['GND']},planes
roles={'+5V':'Outer-layer bridge across the existing USB/reset/CC routing; three pairs.',
       'USB_SENSE':'Outer-layer bridges across the reset trace and MCU fanout; two pairs.',
       'USB_CONN_D+':'Connect the duplicated USB-C D+ contacts on B.Cu; one pair.',
       'USB_CONN_D-':'Connect the duplicated USB-C D- contacts on B.Cu; one pair.',
       'GND':'Connect local top ground copper to the GND plane: U3, R105, three ceramics and four bulk capacitors.'}
vias=[]
for v in b.GetTracks():
    if not isinstance(v,p.PCB_VIA) or v.m_Uuid.AsString() in ids:continue
    assert v.GetNetname() in roles,v.GetNetname()
    vias.append({'net':v.GetNetname(),'x_mm':round(p.ToMM(v.GetPosition().x),4),'y_mm':round(p.ToMM(v.GetPosition().y),4),'purpose':roles[v.GetNetname()]})
result={'bottom_components':bottom,'inner_layer_tracks':len(inner),'inner_plane_nets':planes,'added_vias_by_net':dict(collections.Counter(v['net'] for v in vias)),'added_vias':vias}
(root/'docs/v0.3.1/layer-via-review.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps({k:v for k,v in result.items() if k!='added_vias'},indent=2))
