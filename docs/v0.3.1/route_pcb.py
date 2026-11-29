"""Conservative grid fanout router; KiCad DRC remains the authoritative check."""
import heapq, math, itertools, json
from pathlib import Path
import numpy as np
import pcbnew as p
root=Path(__file__).resolve().parents[2]
b=p.LoadBoard(str(root/'smart_motor_controller.kicad_pcb'))
layers=[p.F_Cu,p.B_Cu,p.In2_Cu]
def pt(v):return (p.ToMM(v.x),p.ToMM(v.y))
def vec(a):return p.VECTOR2I(p.FromMM(a[0]),p.FromMM(a[1]))
def pad(ref,num):return next(x for x in b.FindFootprintByReference(ref).Pads() if x.GetNumber()==num)
def shape_items():
    out=[]
    for f in b.GetFootprints():
        for x in f.Pads():
            pos=pt(x.GetPosition());sz=pt(x.GetSize());drill=pt(x.GetDrillSize());ls=[i for i,l in enumerate(layers) if x.IsOnLayer(l)]
            if drill[0]>0:ls=list(range(3));sz=tuple(max(a,d) for a,d in zip(sz,drill))
            if not ls:continue
            out.append(('pad',str(x.GetNetname()),ls,pos,sz,x.GetOrientationDegrees(),x.GetShape()==p.PAD_SHAPE_CIRCLE))
    for t in b.GetTracks():
        if isinstance(t,p.PCB_VIA):out.append(('seg',str(t.GetNetname()),list(range(3)),pt(t.GetPosition()),pt(t.GetPosition()),p.ToMM(t.GetWidth(p.F_Cu))/2))
        elif t.GetLayer() in layers:out.append(('seg',str(t.GetNetname()),[layers.index(t.GetLayer())],pt(t.GetStart()),pt(t.GetEnd()),p.ToMM(t.GetWidth())/2))
    return out
def mask(items,name,bounds,step,radius):
    x0,y0,x1,y1=bounds
    xs=np.arange(x0,x1+step/2,step);ys=np.arange(y0,y1+step/2,step)
    result=np.zeros((3,len(ys),len(xs)),dtype=bool)
    clearance=.21+radius
    for item in items:
        kind,net,ls,a,z,*rest=item
        if net==name:continue
        if kind=='pad':
            sx,sy=z;angle,circle=rest;ang=math.radians(angle)
            ext=max(sx,sy)/2+clearance
            bx0,bx1=a[0]-ext,a[0]+ext;by0,by1=a[1]-ext,a[1]+ext
        else:
            ext=rest[0]+clearance;bx0,bx1=min(a[0],z[0])-ext,max(a[0],z[0])+ext;by0,by1=min(a[1],z[1])-ext,max(a[1],z[1])+ext
        i0=max(0,int(math.floor((bx0-x0)/step)));i1=min(len(xs),int(math.ceil((bx1-x0)/step))+1)
        j0=max(0,int(math.floor((by0-y0)/step)));j1=min(len(ys),int(math.ceil((by1-y0)/step))+1)
        if i1<=i0 or j1<=j0:continue
        xx,yy=np.meshgrid(xs[i0:i1],ys[j0:j1]);dx=xx-a[0];dy=yy-a[1]
        if kind=='pad':
            if circle:hit=dx*dx+dy*dy<=ext*ext
            else:
                u=dx*math.cos(ang)-dy*math.sin(ang);v=dx*math.sin(ang)+dy*math.cos(ang)
                qx=np.maximum(abs(u)-sx/2,0);qy=np.maximum(abs(v)-sy/2,0)
                hit=qx*qx+qy*qy<=clearance*clearance
        else:
            vx,vy=z[0]-a[0],z[1]-a[1];dd=vx*vx+vy*vy
            q=np.clip((dx*vx+dy*vy)/dd,0,1) if dd else 0
            hit=(dx-q*vx)**2+(dy-q*vy)**2<=ext*ext
        for l in ls:result[l,j0:j1,i0:i1]|=hit
    return result,xs,ys
def route(name,start,end,sl=0,el=0,width=.2,allowed=(0,1,2),margin=4):
    step=.05
    bounds=(max(123.5,math.floor((min(start[0],end[0])-margin)/step)*step),max(56,math.floor((min(start[1],end[1])-margin)/step)*step),min(197.5,max(start[0],end[0])+margin),min(115,max(start[1],end[1])+margin))
    items=shape_items();occ,xs,ys=mask(items,name,bounds,step,width/2+.005)
    vm,_,_=mask(items,name,bounds,step,.3+.005);vm=np.any(vm,axis=0)
    xx,yy=np.meshgrid(xs,ys)
    for t in b.GetTracks():
        if isinstance(t,p.PCB_VIA):
            vx,vy=pt(t.GetPosition());rr=p.ToMM(t.GetDrillValue())/2+.15+.26
            vm|=(xx-vx)**2+(yy-vy)**2<rr*rr
    def index(a,l):return (l,round((a[1]-ys[0])/step),round((a[0]-xs[0])/step))
    src=index(start,sl);dst=index(end,el)
    if occ[src] or occ[dst]:
        for item in items:
            mm,_,_=mask([item],name,bounds,step,width/2+.005)
            if mm[src] or mm[dst]:print('BLOCKER',item,flush=True)
        raise RuntimeError(f'Blocked endpoint {name} {start} {end} {occ[src]} {occ[dst]}')
    def h(v):return math.hypot(v[1]-dst[1],v[2]-dst[2])+(20 if v[0]!=dst[0] else 0)
    todo=[(h(src),0,src)];prev={};cost={src:0};closed=set()
    while todo:
        _,g,v=heapq.heappop(todo)
        if v in closed:continue
        if v==dst:break
        closed.add(v);l,y,x=v
        candidates=[]
        for dx,dy in [(1,0),(-1,0),(0,1),(0,-1),(1,1),(1,-1),(-1,1),(-1,-1)]:
            xx,yy=x+dx,y+dy
            if not (0<=xx<len(xs) and 0<=yy<len(ys)):continue
            if occ[l,yy,xx] or (dx and dy and (occ[l,y,xx] or occ[l,yy,x])):continue
            candidates.append(((l,yy,xx),(1.41421356 if dx and dy else 1)*(1 if l==0 else 1.06)))
        if not vm[y,x]:
            for ll in allowed:
                if ll!=l:candidates.append(((ll,y,x),100))
        for q,stepcost in candidates:
            ng=g+stepcost
            if ng<cost.get(q,float('inf')):cost[q]=ng;prev[q]=v;heapq.heappush(todo,(ng+h(q),ng,q))
    else:raise RuntimeError('No route '+name)
    path=[dst]
    while path[-1]!=src:path.append(prev[path[-1]])
    path.reverse()
    simple=[path[0]];i=0
    while i<len(path)-1:
        l,y,x=path[i];chosen=i+1
        limit=i+1
        while limit<len(path) and path[limit][0]==l:limit+=1
        for j in range(limit-1,i,-1):
            _,yy,xx=path[j];dx,dy=xx-x,yy-y
            if dx and dy and abs(dx)!=abs(dy):continue
            count=max(abs(dx),abs(dy))*2+1
            gx=np.rint(np.linspace(x,xx,count)).astype(int);gy=np.rint(np.linspace(y,yy,count)).astype(int)
            if not np.any(occ[l,gy,gx]):chosen=j;break
        simple.append(path[chosen]);i=chosen
    path=simple
    # Compress collinear grid edges, preserve every layer change.
    keep=[path[0]]
    for i in range(1,len(path)-1):
        a,v,z=path[i-1:i+2]
        if tuple(v[k]-a[k] for k in range(3))!=tuple(z[k]-v[k] for k in range(3)):keep.append(v)
    keep.append(path[-1]);coords=[(l,(float(xs[x]),float(ys[y]))) for l,y,x in keep]
    coords[0]=(sl,start);coords[-1]=(el,end)
    ni=b.FindNet(name)
    for (l,a),(ll,z) in zip(coords,coords[1:]):
        if l!=ll:
            if any(isinstance(t,p.PCB_VIA) and t.GetNetname()==name and math.dist(pt(t.GetPosition()),a)<.01 for t in b.GetTracks()):continue
            via=p.PCB_VIA(b);via.SetPosition(vec(a));via.SetWidth(p.FromMM(.6));via.SetDrill(p.FromMM(.3));via.SetViaType(p.VIATYPE_THROUGH);via.SetLayerPair(p.F_Cu,p.B_Cu);via.SetNet(ni);b.Add(via)
        else:
            t=p.PCB_TRACK(b);t.SetStart(vec(a));t.SetEnd(vec(z));t.SetWidth(p.FromMM(width));t.SetLayer(layers[l]);t.SetNet(ni);b.Add(t)
    print('Routed',name,len(coords),'corners',round(cost[dst]*step,2),'weighted mm',flush=True)
def link(a,an,z,zn,**kw):
    pa,pz=pad(a,an),pad(z,zn);assert pa.GetNetname()==pz.GetNetname()
    route(str(pa.GetNetname()),pt(pa.GetPosition()),pt(pz.GetPosition()),next(i for i,l in enumerate(layers) if pa.IsOnLayer(l)),next(i for i,l in enumerate(layers) if pz.IsOnLayer(l)),**kw)
def fanout(num,points):
    pp=pad('J10',num);ni=pp.GetNet()
    for a,z in zip(points,points[1:]):
        t=p.PCB_TRACK(b);t.SetStart(vec(a));t.SetEnd(vec(z));t.SetWidth(p.FromMM(.2));t.SetLayer(p.F_Cu);t.SetNet(ni);b.Add(t)
    v=p.PCB_VIA(b);v.SetPosition(vec(points[-1]));v.SetWidth(p.FromMM(.6));v.SetDrill(p.FromMM(.3));v.SetViaType(p.VIATYPE_THROUGH);v.SetLayerPair(p.F_Cu,p.B_Cu);v.SetNet(ni);b.Add(v)
fanout('B7',[(130.33,70.35),(131.3,70.35),(131.6,70.05)])
fanout('A6',[(130.33,70.85),(132.0,70.85)])
fanout('A7',[(130.33,71.35),(131.4,71.35),(131.7,71.65)])
fanout('B6',[(130.33,71.85),(131.0,71.85),(131.75,72.6),(132.1,72.6)])
route('USB_CONN_D-',(131.6,70.05),(131.7,71.65),1,1,allowed=(1,))
route('USB_CONN_D-',(131.6,70.05),(133.15,69.95),1,0,allowed=(0,1))
route('USB_CONN_D+',(132.0,70.85),(132.1,72.6),1,1,allowed=(1,))
route('USB_CONN_D+',(132.1,72.6),(133.15,71.85),1,0,allowed=(0,1))
for args in [('J10','A5','R105','1'),('J10','B5','R106','1'),('J10','A4','J10','A9'),('J10','A4','U3','5'),('R107','2','TP2','1'),('R107','1','R108','2'),('R108','2','U2','42'),('R109','2','U2','28')]:link(*args)
link('TP2','1','U3','5')
route('+5V',pt(pad('U3','5').GetPosition()),(124.9,82.0),width=.4)
route('GND',pt(pad('R106','2').GetPosition()),(129.755,75.42),1,1)
link('R109','1','U2','18',width=.25)
for ref in ['C301','C303','C305','C307']:
    for num in ['1','2']:
        pp=pad(ref,num);xy=pt(pp.GetPosition());route(str(pp.GetNetname()),xy,(xy[0]+({'C303':3.2,'C305':3,'C307':3}.get(ref,1.5)),xy[1]+1.5),width=.4)
b.BuildConnectivity();p.SaveBoard(str(root/'smart_motor_controller.kicad_pcb'),b)
