from pathlib import Path
import math, heapq
import numpy as np
import pcbnew as p
root=Path(__file__).resolve().parents[2]
exec((Path(__file__).with_name('route_pcb.py')).read_text().split('def route(')[0])
project=root/'smart_motor_controller.kicad_pro';pro=project.read_bytes()
def xy(v):return tuple(round(x,4) for x in pt(v))
def candidates(a,z):
    dx=z[0]-a[0];dy=z[1]-a[1];sx=1 if dx>=0 else -1;sy=1 if dy>=0 else -1
    if abs(dx)<1e-5 or abs(dy)<1e-5 or abs(abs(dx)-abs(dy))<1e-5:return [[a,z]]
    if abs(dx)>abs(dy):return [[a,(a[0]+sx*abs(dy),z[1]),z],[a,(z[0]-sx*abs(dy),a[1]),z]]
    return [[a,(z[0],a[1]+sy*abs(dx)),z],[a,(a[0],z[1]-sy*abs(dx)),z]]
for origin in [(133.3,72.85),(160.8,94.6),(174.,94.6),(186.6,94.6),(171.25,81.65)]:
    v=next(t for t in b.GetTracks() if isinstance(t,p.PCB_VIA) and xy(t.GetPosition())==origin)
    attached=[t for t in b.GetTracks() if not isinstance(t,p.PCB_VIA) and t.GetNetCode()==v.GetNetCode() and origin in (xy(t.GetStart()),xy(t.GetEnd()))]
    ends=[(t,xy(t.GetEnd()) if xy(t.GetStart())==origin else xy(t.GetStart())) for t in attached]
    name=v.GetNetname();bounds=(origin[0]-4,origin[1]-4,origin[0]+4,origin[1]+4);step=.025;items=shape_items()
    vm,xs,ys=mask(items,name,bounds,step,p.ToMM(v.GetWidth(p.F_Cu))/2+.04);vm=np.any(vm,axis=0)
    # All SMD lands, including same-net lands, are forbidden for via copper.
    ownpads=[(kind,'__PAD__',ls,a,z,*rest) for kind,net,ls,a,z,*rest in items if kind=='pad']
    pm,_,_=mask(ownpads,name,bounds,step,p.ToMM(v.GetWidth(p.F_Cu))/2);vm|=np.any(pm,axis=0)
    masks={t.GetWidth():mask(items,name,bounds,step,p.ToMM(t.GetWidth())/2+.005)[0] for t in attached}
    def clear(a,z,t):
        n=max(2,math.ceil(math.dist(a,z)*150));xx=np.rint((np.linspace(a[0],z[0],n)-xs[0])/step).astype(int);yy=np.rint((np.linspace(a[1],z[1],n)-ys[0])/step).astype(int)
        return xx.min()>=0 and yy.min()>=0 and xx.max()<len(xs) and yy.max()<len(ys) and not np.any(masks[t.GetWidth()][layers.index(t.GetLayer()),yy,xx])
    choices=[(round(origin[0]+dx*.05,4),round(origin[1]+dy*.05,4)) for dx in range(-65,66) for dy in range(-65,66)]
    choices.sort(key=lambda a:sum(math.dist(a,z) for t,z in ends)+.2*math.dist(a,origin))
    print('ENDPOINTS',origin,[(z,bool(masks[t.GetWidth()][layers.index(t.GetLayer()),round((z[1]-ys[0])/step),round((z[0]-xs[0])/step)])) for t,z in ends], 'viafree',sum(not vm[round((a[1]-ys[0])/step),round((a[0]-xs[0])/step)] for a in choices),flush=True)
    for dest in choices:
        ix=round((dest[0]-xs[0])/step);iy=round((dest[1]-ys[0])/step)
        if vm[iy,ix]:continue
        if any(isinstance(t,p.PCB_VIA) and t!=v and math.dist(pt(t.GetPosition()),dest)<.65 for t in b.GetTracks()):continue
        paths=[]
        for t,z in ends:
            route=next((r for r in candidates(dest,z) if all(clear(a,c,t) for a,c in zip(r,r[1:]))),None)
            if route is None:break
            paths.append((t,route))
        if len(paths)==len(ends):break
    else:
        # A narrow escape may need more than two legs: search each existing layer.
        for dest in [a for a in choices if not vm[round((a[1]-ys[0])/step),round((a[0]-xs[0])/step)]][:300]:
            ix=round((dest[0]-xs[0])/step);iy=round((dest[1]-ys[0])/step)
            if vm[iy,ix]:continue
            paths=[]
            for t,z in ends:
                plane=masks[t.GetWidth()][layers.index(t.GetLayer())]
                src=(ix,iy);dst=(round((z[0]-xs[0])/step),round((z[1]-ys[0])/step))
                todo=[(0,src)];cost={src:0};prev={};found=False
                while todo:
                    _,a=heapq.heappop(todo)
                    if a==dst:found=True;break
                    for dx,dy in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
                        q=(a[0]+dx,a[1]+dy)
                        if not (0<=q[0]<len(xs) and 0<=q[1]<len(ys)) or plane[q[1],q[0]]:continue
                        if dx and dy and (plane[a[1],q[0]] or plane[q[1],a[0]]):continue
                        ng=cost[a]+math.hypot(dx,dy)
                        if ng<cost.get(q,1e20):cost[q]=ng;prev[q]=a;heapq.heappush(todo,(ng+math.dist(q,dst),q))
                if not found:break
                path=[dst]
                while path[-1]!=src:path.append(prev[path[-1]])
                path.reverse();route=[dest]
                for i in range(1,len(path)-1):
                    a,c,z2=path[i-1:i+2]
                    if (c[0]-a[0],c[1]-a[1])!=(z2[0]-c[0],z2[1]-c[1]):route.append((float(xs[c[0]]),float(ys[c[1]])))
                route.append(z);paths.append((t,route))
            if len(paths)==len(ends):break
        else:raise RuntimeError(('No clear via fanout',origin))
    v.SetPosition(vec(dest))
    for t,route in paths:
        layer=t.GetLayer();width=t.GetWidth();net=t.GetNetCode();b.RemoveNative(t)
        for a,z in zip(route,route[1:]):
            q=p.PCB_TRACK(b);q.SetStart(vec(a));q.SetEnd(vec(z));q.SetLayer(layer);q.SetWidth(width);q.SetNetCode(net);b.Add(q)
    print(origin,'->',dest,flush=True)
# The former CC2 via was directly in the bottom pad; add its explicit fanout.
t=p.PCB_TRACK(b);t.SetStart(vec((132,77)));t.SetEnd(vec((132,75.825)));t.SetLayer(p.B_Cu);t.SetWidth(p.FromMM(.2));t.SetNet(b.FindNet('Net-(J10-CC2)'));b.Add(t)
for t in b.GetTracks():
    if isinstance(t,p.PCB_VIA) or t.GetNetname()!='+5V' or t.GetLayer()!=p.F_Cu:continue
    for getter,setter in [(t.GetStart,t.SetStart),(t.GetEnd,t.SetEnd)]:
        if xy(getter())==(129.7,68.7):setter(vec((129.8,68.7)))
b.BuildConnectivity();p.SaveBoard(str(root/'smart_motor_controller.kicad_pcb'),b);project.write_bytes(pro)
