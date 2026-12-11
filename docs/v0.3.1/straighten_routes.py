"""Simplify added routing into clear horizontal/vertical/45-degree runs.

Preserves pads, vias, branch points, net, layer and width. DRC must follow.
"""
from pathlib import Path
import math, json
import pcbnew as p
import numpy as np
root=Path(__file__).resolve().parents[2]
# Reuse the conservative pad/track obstacle rasterizer, without running routing.
exec((Path(__file__).with_name('route_pcb.py')).read_text().split('def route(')[0].replace('        if net==name:continue', '        if net==name:continue\n        clearance=(.27 if kind==\'pad\' and not net else .21)+radius'))
project=root/'smart_motor_controller.kicad_pro';pro=project.read_bytes()
baseline=p.LoadBoard(str(root/'docs/v0.3.1/baseline.kicad_pcb'))
old={t.m_Uuid.AsString() for t in baseline.GetTracks()}
tracks=[t for t in b.GetTracks() if not isinstance(t,p.PCB_VIA)]
def xy(v):return (v.x,v.y)
anchors=set()
for f in b.GetFootprints():
    for pad in f.Pads():
        for layer in layers:
            if pad.IsOnLayer(layer):anchors.add((pad.GetNetCode(),layer,xy(pad.GetPosition())))
for via in b.GetTracks():
    if isinstance(via,p.PCB_VIA):
        for layer in layers:anchors.add((via.GetNetCode(),layer,xy(via.GetPosition())))
groups={}
for t in tracks:groups.setdefault((t.GetNetCode(),t.GetLayer(),t.GetWidth()),[]).append(t)
changes=[]
for (net,layer,width),ts in groups.items():
    if layer not in layers:continue
    graph={}
    for t in ts:
        for v in (t.GetStart(),t.GetEnd()):graph.setdefault(xy(v),[]).append(t)
    fixed={q for q,edges in graph.items() if len(edges)!=2 or (net,layer,q) in anchors or any(e.m_Uuid.AsString() in old for e in edges)}
    used=set()
    for start in sorted(fixed):
        for first in graph[start]:
            if first.m_Uuid.AsString() in used or first.m_Uuid.AsString() in old:continue
            chain=[];points=[start];current=start;t=first
            while True:
                uid=t.m_Uuid.AsString()
                if uid in used:break
                used.add(uid);chain.append(t)
                end=xy(t.GetEnd()) if xy(t.GetStart())==current else xy(t.GetStart());points.append(end)
                if end in fixed:break
                candidates=[e for e in graph[end] if e.m_Uuid.AsString()!=uid]
                if len(candidates)!=1:break
                current=end;t=candidates[0]
            if not chain:continue
            points=[(x/1e6,y/1e6) for x,y in points]
            name=chain[0].GetNetname();step=.025
            bounds=(min(x for x,y in points)-1,min(y for x,y in points)-1,max(x for x,y in points)+1,max(y for x,y in points)+1)
            occ,xs,ys=mask(shape_items(),name,bounds,step,width/2e6+.01);plane=occ[layers.index(layer)]
            def clear(a,z):
                count=max(2,math.ceil(math.dist(a,z)/(step/3)))
                xx=np.rint((np.linspace(a[0],z[0],count)-xs[0])/step).astype(int)
                yy=np.rint((np.linspace(a[1],z[1],count)-ys[0])/step).astype(int)
                if xx.min()<0 or yy.min()<0 or xx.max()>=len(xs) or yy.max()>=len(ys):return False
                return not np.any(plane[yy,xx])
            def options(a,z):
                dx=z[0]-a[0];dy=z[1]-a[1];sx=1 if dx>=0 else -1;sy=1 if dy>=0 else -1
                if abs(dx)<1e-6 or abs(dy)<1e-6 or abs(abs(dx)-abs(dy))<1e-6:yield [a,z]
                elif abs(dx)>abs(dy):
                    yield [a,(a[0]+sx*abs(dy),z[1]),z]
                    yield [a,(z[0]-sx*abs(dy),a[1]),z]
                else:
                    yield [a,(z[0],a[1]+sy*abs(dx)),z]
                    yield [a,(a[0],z[1]-sy*abs(dx)),z]
            result=[points[0]];i=0
            while i<len(points)-1:
                chosen=None
                for j in range(len(points)-1,i+1,-1):
                    for route in options(points[i],points[j]):
                        if len(route)-1>j-i:continue
                        if all(clear(a,z) for a,z in zip(route,route[1:])):chosen=(j,route);break
                    if chosen:break
                if chosen:j,route=chosen;result.extend(route[1:]);i=j
                else:
                    a,z=points[i:i+2]
                    route=next((r for r in options(a,z) if all(clear(q,w) for q,w in zip(r,r[1:]))),[a,z])
                    result.extend(route[1:]);i+=1
            if result==points:continue
            for t in chain:b.RemoveNative(t)
            for a,z in zip(result,result[1:]):
                t=p.PCB_TRACK(b);t.SetStart(vec(a));t.SetEnd(vec(z));t.SetWidth(width);t.SetLayer(layer);t.SetNetCode(net);b.Add(t)
            changes.append({'net':name,'layer':b.GetLayerName(layer),'before_segments':len(chain),'after_segments':len(result)-1})
b.BuildConnectivity();p.ZONE_FILLER(b).Fill(b.Zones());p.SaveBoard(str(root/'smart_motor_controller.kicad_pcb'),b);project.write_bytes(pro)
(root/'docs/v0.3.1/straightening.json').write_text(json.dumps(changes,indent=2)+'\n')
print(json.dumps(changes,indent=2))
