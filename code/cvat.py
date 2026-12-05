import xml.etree.ElementTree as E
from collections import Counter,defaultdict
from itertools import combinations
from functools import cached_property
from dataclasses import dataclass
from pathlib import Path
import numpy as np, json, math, sys
from PIL import Image,ImageDraw

CLASSES="lane drivable traffic_light traffic_sign crosswalk".split()
ATTR={"lane":["style","color"],"traffic_light":["color"],"traffic_sign":["group"]}
PEOPLE=["Trại","Quang","Hùng"]
FILES=[["Trai-c01.xml","nhom1_c01_quang.xml","c01_Hung(1).xml"],["Trai-c02.xml","nhom1_c02_quang.xml","c02_Hung(1).xml"]]
W,H=1280,720
@dataclass
class Shape:
    label:str
    kind:str
    id:str
    p:np.ndarray
    att:dict
    occluded:bool=False
    @cached_property
    def mask(self):
        im=Image.new("1",(W,H)); d=ImageDraw.Draw(im)
        pts=[tuple(x) for x in np.rint(self.p).astype(int)]
        if self.kind=="polyline": d.line(pts,fill=1,width=11,joint="curve")
        else: d.polygon(pts,fill=1)
        a=np.asarray(im,dtype=bool)
        return a,int(a.sum())

def xy(n):
    if n.tag=="box": return np.array([[float(n.get("xtl")),float(n.get("ytl"))],[float(n.get("xbr")),float(n.get("ybr"))]])
    return np.array([[float(q) for q in p.split(",")] for p in n.get("points").split(";")])
def att(n):
    return {a.get("name"):a.text.strip() for a in n.findall("attribute") if a.text and a.text.strip()}
def sample(p,n,closed=False):
    if closed:p=np.concatenate([p,p[:1]])
    s=np.r_[0,np.cumsum(np.linalg.norm(np.diff(p,axis=0),axis=1))]
    t=np.linspace(0,s[-1],n,endpoint=not closed)
    return np.c_[np.interp(t,s,p[:,0]),np.interp(t,s,p[:,1])]
def mergepts(a,b,r,k):
    if len(a)==len(b):return a*(1-r)+b*r
    closed=k=="polygon"
    n=max(len(a),len(b),24)
    a,b=sample(a,n,closed),sample(b,n,closed)
    if closed:
        b=min((np.roll(o,z,axis=0) for o in [b,b[::-1]] for z in range(n)),key=lambda o:np.square(a-o).sum())
    return a*(1-r)+b*r

def parse(p):
    root=E.parse(p).getroot(); meta=root.find("meta/task")
    if meta is None:meta=root.find("meta/job")
    assert (meta.findtext("size"),meta.findtext("start_frame"),meta.findtext("stop_frame"))==("20","0","19")
    names={l.findtext("name") for l in meta.findall("labels/label")}
    out=[[] for _ in range(20)]; images=root.findall("image")
    skipped=[]; extrap=[]
    for i in images:
        f=int(i.get("id"));assert (i.get("width"),i.get("height"))==("1280","720")
        for j,n in enumerate(i):
            if n.tag in ("box","polyline","polygon"):
                out[f].append(Shape(n.get("label"),n.tag,f"f{f:02}/{j}",xy(n),att(n),n.get("occluded")=="1"))
    for tr in root.findall("track"):
        label=tr.get("label"); tid=tr.get("id")
        ns=sorted(((int(n.get("frame")),n) for n in tr if n.tag in ("box","polyline","polygon")),key=lambda v:v[0])
        assert ns and len(set(i for i,n in ns))==len(ns)
        vals=att(tr)
        for idx,(f,n) in enumerate(ns):
            vals.update(att(n))
            end,z=ns[idx+1] if idx+1<len(ns) else (20,None)
            if n.get("outside")=="1":continue
            if z is None and f<19:extrap.append([label,tid,f+1,19])
            for i in range(f,min(20,end)):
                ps=xy(n)
                if i>f and z is not None:
                    if z.tag!=n.tag:skipped.append([label,tid,i]);continue
                    ps=mergepts(ps,xy(z),(i-f)/(end-f),n.tag)
                out[i].append(Shape(label,n.tag,tid,ps,dict(vals),n.get("occluded")=="1"))
    assert all(s.label in CLASSES and np.isfinite(s.p).all() for frame in out for s in frame)
    return out,{"labels":sorted(names),"type":"Ảnh, không có track" if images else "Track","per_class":{cl:sum(s.label==cl for frame in out for s in frame) for cl in CLASSES},"firstlast":[images[0].get("name"),images[-1].get("name")] if images else None,"last_visibility_extended":len(extrap),"geometry_type_gaps":len(skipped)}

def iou(a,b):
    if a.kind==b.kind=="box":
        u,v=a.p; x,y=b.p
        inter=float(np.prod(np.maximum(0,np.minimum(v,y)-np.maximum(u,x))))
        den=float(np.prod(v-u)+np.prod(y-x))-inter
    elif a.kind==b.kind and a.kind in ("polygon","polyline"):
        ma,aa=a.mask; mb,bb=b.mask
        inter=int(np.count_nonzero(ma&mb));den=aa+bb-inter
    else:return 0
    return inter/den if den else 0

def lane_dist(a,b):
    def directed(p,q):
        a,b=q[:-1],q[1:];v=b-a
        x=sample(p,49)[:,None,:]-a[None,:,:]
        d=np.maximum((v*v).sum(1),1e-12)
        t=np.clip((x*v).sum(2)/d,0,1)
        return np.linalg.norm(x-t[:,:,None]*v,axis=2).min(1).mean()
    return float((directed(a.p,b.p)+directed(b.p,a.p))/2)
def greedy(A,B,score,threshold,lower=False):
    s=[(score(a,b),i,j) for i,a in enumerate(A) for j,b in enumerate(B)]
    match=[]; aa=set();bb=set()
    for v,i,j in sorted(s,key=lambda q:(q[0] if lower else -q[0],q[1],q[2])):
        if (v>threshold if lower else v<threshold):break
        if i in aa or j in bb:continue
        aa.add(i);bb.add(j);match.append((A[i],B[j],v))
    return match,len(A)-len(aa),len(B)-len(bb)
def kappa(p):
    if not p:return None,None,None
    n=len(p);a,b=map(Counter,zip(*p))
    po=sum(x==y for x,y in p)/n
    pe=sum(a[k]*b[k] for k in a.keys()|b.keys())/n**2
    return ((po-pe)/(1-pe) if pe<1 else None),po,pe

def flicker(F):
    rows=[]
    for f in range(1,19):
        L=[{(s.label,s.id):s for s in F[i]} for i in (f-1,f,f+1)]
        for l,id in sorted(set(L[0])&set(L[1])&set(L[2])):
            ats=[x[l,id].att for x in L]
            for k in ATTR.get(l,[]):
                v=[a.get(k) for a in ats]
                if all(x is not None and x!="unknown" for x in v) and v[0]==v[2]!=v[1]:
                    rows.append([l,id,k,f,*v])
    return rows

