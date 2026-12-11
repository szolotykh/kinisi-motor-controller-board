import pcbnew as p, json
from pathlib import Path
b=p.LoadBoard('smart_motor_controller.kicad_pcb')
def pt(v): return [round(p.ToMM(v.x),4),round(p.ToMM(v.y),4)]
for f in b.GetFootprints():
    if f.GetReference() in ['J10','U2','U3','R103','R104','TP2','C302','C304','C306','C308','R101']:
        print(f.GetReference(),str(f.GetFPID()),pt(f.GetPosition()),f.GetOrientationDegrees(),f.GetLayerName())
        print([(x.GetNumber(),pt(x.GetPosition()),x.GetNetname()) for x in f.Pads()])
print('bounds',pt(b.GetBoardEdgesBoundingBox().GetPosition()),pt(b.GetBoardEdgesBoundingBox().GetSize()))
print('tracks M3',[(pt(t.GetStart()),pt(t.GetEnd()),t.GetLayerName(),p.ToMM(t.GetWidth())) for t in b.GetTracks() if t.GetNetname()=='M3_OUT2'])
