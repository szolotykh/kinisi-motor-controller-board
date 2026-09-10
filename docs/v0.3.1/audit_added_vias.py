"""Reject added via copper overlapping any SMD land (including the same net)."""
from pathlib import Path
import pcbnew as p
import math,json
root=Path(__file__).resolve().parents[2]
b=p.LoadBoard(str(root/'smart_motor_controller.kicad_pcb'))
baseline=p.LoadBoard(str(root/'docs/v0.3.1/baseline.kicad_pcb'))
old={t.m_Uuid.AsString() for t in baseline.GetTracks()}
violations=[];count=0;minimum=1e9
for v in b.GetTracks():
    if not isinstance(v,p.PCB_VIA) or v.m_Uuid.AsString() in old:continue
    count+=1
    for f in b.GetFootprints():
        for q in f.Pads():
            if q.GetAttribute()!=p.PAD_ATTRIB_SMD:continue
            dx=p.ToMM(v.GetPosition().x-q.GetPosition().x);dy=p.ToMM(v.GetPosition().y-q.GetPosition().y)
            a=math.radians(q.GetOrientationDegrees());u=dx*math.cos(a)-dy*math.sin(a);w=dx*math.sin(a)+dy*math.cos(a)
            distance=math.hypot(max(abs(u)-p.ToMM(q.GetSize().x)/2,0),max(abs(w)-p.ToMM(q.GetSize().y)/2,0))
            if q.GetShape()==p.PAD_SHAPE_CIRCLE:distance=max(math.hypot(dx,dy)-p.ToMM(q.GetSize().x)/2,0)
            gap=distance-p.ToMM(v.GetWidth(p.F_Cu))/2;minimum=min(minimum,gap)
            if gap<.099:violations.append({'net':v.GetNetname(),'ref':f.GetReference(),'pad':q.GetNumber(),'gap_mm':round(gap,4)})
result={'added_vias_checked':count,'minimum_copper_to_SMD_land_gap_mm':round(minimum,4),'required_gap_mm':.1,'violations':violations}
(root/'docs/v0.3.1/via-pad-audit.json').write_text(json.dumps(result,indent=2)+'\n')
print(json.dumps(result,indent=2));assert not violations
