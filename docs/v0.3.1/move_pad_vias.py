"""Move added vias outside SMD lands, preserving every attached connection."""
from pathlib import Path
import pcbnew as p
root=Path(__file__).resolve().parents[2]
project=root/'smart_motor_controller.kicad_pro';pro=project.read_bytes()
b=p.LoadBoard(str(root/'smart_motor_controller.kicad_pcb'))
def xy(v):return (round(p.ToMM(v.x),4),round(p.ToMM(v.y),4))
def vec(a):return p.VECTOR2I(p.FromMM(a[0]),p.FromMM(a[1]))
moves={(135.15,70.8):(137.1,70.9),(135.75,70.8):(137.1,70.9),(136.25,71.1):(137.1,70.9),
       (135.5,64.6):(135.1,65.5),(132.5,72.2):(133.3,72.85),(137.4,66.5):(138.1,68.0),
       (132.0,75.85):(132.0,77.0),(160.45,93.75):(160.8,94.6),
       (173.7,94.25):(174.0,94.6),(186.3,94.25):(186.6,94.6),
       (171.25,81.35):(171.25,81.65),(134.1,70.9):(134.2,70.9)}
for x in [148.9,161.5,174.1,186.6]:moves[x,100.1]=(x-1.6,101.3)
vias={xy(t.GetPosition()):t for t in b.GetTracks() if isinstance(t,p.PCB_VIA)}
for old,new in moves.items():
    if old not in vias:continue
    v=vias[old]
    for t in b.GetTracks():
        if isinstance(t,p.PCB_VIA) or t.GetNetCode()!=v.GetNetCode():continue
        if xy(t.GetStart())==old:t.SetStart(vec(new))
        if xy(t.GetEnd())==old:t.SetEnd(vec(new))
    v.SetPosition(vec(new))
seen=set()
for t in list(b.GetTracks()):
    if isinstance(t,p.PCB_VIA):
        key=(t.GetNetCode(),xy(t.GetPosition()))
        if key in seen:b.RemoveNative(t)
        seen.add(key)
    elif t.GetStart()==t.GetEnd():b.RemoveNative(t)
b.BuildConnectivity();p.SaveBoard(str(root/'smart_motor_controller.kicad_pcb'),b);project.write_bytes(pro)
