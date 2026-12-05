import collections, csv, hashlib, io, json, math, subprocess, contextlib, tempfile
from pathlib import Path
from itertools import combinations
from PIL import Image, ImageDraw, ImageOps
from cvat import parse, greedy, iou, kappa, flicker, lane_dist, sample, CLASSES, ATTR, np

def save(path,data):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    with path.open("w",encoding="utf-8") as f:
        json.dump(data,f,ensure_ascii=False,indent=2,allow_nan=False)
    print(path)

def csvout(path,rows):
    path=Path(path);path.parent.mkdir(parents=True,exist_ok=True)
    if not rows:return
    with path.open("w",encoding="utf-8-sig",newline="") as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]));w.writeheader();w.writerows(rows)

def at(path): return parse(Path(path))

def pair(clip,na,nb,F,G,ma,mb,cutoff):
    counts=[]; attrs=[]; switches=[]; lanes=[]; frames=[]; compares=0
    track_ok=ma["type"]==mb["type"]=="Track"
    num=[0,0,0]
    for label in CLASSES:
        shared=label in ma["labels"] and label in mb["labels"]
        m=a=b=0; aset=collections.defaultdict(list);prev={}
        for f,(left,right) in enumerate(zip(F,G)):
            L=[s for s in left if s.label==label]
            R=[s for s in right if s.label==label]
            matches,u,v=greedy(L,R,iou,cutoff)
            frames.append(dict(clip=clip,A=na,B=nb,label=label,frame=f,matched=len(matches),only_a=u,only_b=v,in_both_schemas=shared))
            m+=len(matches);a+=u;b+=v
            now={x.id:y.id for x,y,_ in matches}
            if track_ok:
                for direction,xmap,ymap in [("A_to_B",prev,now),("B_to_A",{v:k for k,v in prev.items()},{v:k for k,v in now.items()})]:
                    for tid in sorted(xmap.keys()&ymap.keys()):
                        compares+=1
                        if xmap[tid]!=ymap[tid]:
                            switches.append(dict(clip=clip,label=label,frame=f,direction=direction,id=tid,before=xmap[tid],after=ymap[tid]))
            prev=now
            for x,y,_ in matches:
                for k in ATTR.get(label,[]):
                    if k in x.att and k in y.att:aset[k].append((x.att[k],y.att[k]))
            if label=="lane":
                ds,_,_=greedy(L,R,lambda x,y:lane_dist(x,y) if x.att.get("position") and x.att.get("position")==y.att.get("position") else math.inf,math.inf,True)
                ls=[(x,y,v) for x,y,v in ds if math.isfinite(v)]
                if not ls:ls=[(x,y,lane_dist(x,y)) for x,y,_ in matches if not x.att.get("position") or not y.att.get("position")]
                for x,y,d in ls:lanes.append(dict(clip=clip,frame=f,id_a=x.id,id_b=y.id,position=x.att.get("position") or y.att.get("position"),distance_px=d))
        den=2*m+a+b
        counts.append(dict(clip=clip,A=na,B=nb,label=label,matched=m,only_a=a,only_b=b,in_both_schemas=shared,
            precision_b=m/(m+b) if shared and m+b else None,
            recall_b=m/(m+a) if shared and m+a else None,
            f1=2*m/den if shared and den else None))
        if shared:
            num=[num[0]+m,num[1]+a,num[2]+b]
        for k in ATTR.get(label,[]):
            z=aset[k];val,po,pe=kappa(z)
            attrs.append(dict(label=label,attribute=k,n=len(z),kappa=val,observed=po,expected=pe))
    m,a,b=num
    den=2*m+a+b
    return dict(clip=clip,a=na,b=nb,matched=m,only_a=a,only_b=b,f1_micro=2*m/den if den else None,classes=counts,
      attributes=attrs,lane=lanes,frame_counts=frames,id_mapping_change_candidates=switches if track_ok else None,id_comparisons=compares if track_ok else None,
      flicker_candidates={na:flicker(F) if ma["type"]=="Track" else None,nb:flicker(G) if mb["type"]=="Track" else None})

def entry(vals):
    d={}
    for name,path in vals:
        if name in d:raise ValueError(f"Trùng tên người gán: {name}")
        d[name]=at(path)
    return d

def iaa(a):
    clips={"c01":entry(a.c01),"c02":entry(a.c02)}
    if any(len(group)<2 for group in clips.values()):raise ValueError("Mỗi clip cần ít nhất 2 người gán.")
    if set(clips["c01"])!=set(clips["c02"]):raise ValueError("c01/c02 phải dùng cùng danh sách người gán.")
    P=[]
    for c,group in clips.items():
        for n1,n2 in combinations(group,2):
            F,m=group[n1];G,n=group[n2]
            P.append(pair(c,n1,n2,F,G,m,n,a.iou))
    m,A,B=[sum(p[k] for p in P) for k in ('matched','only_a','only_b')]
    dent=2*m+A+B
    result=dict(round=a.round,iou=a.iou,f1_micro=2*m/dent if dent else None,comparison_unit="clip/pair/frame/label; common schemas only",pairs=P)
    save(a.out,result)
    csvout(Path(a.out).with_name(Path(a.out).stem+"_per_class.csv"),[x for p in P for x in p["classes"]])
    for p in P: print(p["clip"],p["a"],p["b"],p["f1_micro"])
    print("F1 micro:",result["f1_micro"])

def tracks(F,labels):
    d=collections.defaultdict(dict)
    for f,line in enumerate(F):
        for x in line:
            if x.label in labels:d[(x.label,x.id)][f]=x
    return d

def prelabel(a):
    F,m=at(a.before);G,n=at(a.after)
    if m["type"]!="Track" or n["type"]!="Track":
        raise ValueError("Cần hai bản xuất có <track>. Bản Shape theo ảnh không đủ.")
    scope=set(a.label or (set(m["labels"])&set(n["labels"])))
    if not scope:raise ValueError("Không có lớp chung giữa hai file.")
    L=tracks(F,scope);R=tracks(G,scope)
    if not L:raise ValueError("Không thấy track pre-label trong các lớp chọn.")
    A=list(L);B=list(R)
    def score(k,l):
        if k[0]!=l[0]:return 0
        if a.same_ids:return int(k==l)
        s=L[k];t=R[l];f=s.keys()&t.keys()
        return sum(iou(s[x],t[x]) for x in f)/len(s.keys()|t.keys())
    M,_,_=greedy(A,B,score,a.track_iou)
    linkedA={k for k,l,_ in M};linkedB={l for k,l,_ in M}
    changes=[]
    def row(st,k,l,score=None):
        ref=L[k] if k else R[l]
        changes.append(dict(status=st,label=(k or l)[0],before_id=k[1] if k else "",after_id=l[1] if l else "",
                            frames=list(sorted(ref)),score=score))
    for k,l,v in M:
        left,right=L[k],R[l]
        same= left.keys()==right.keys() and all(
            left[x].kind==right[x].kind and left[x].att==right[x].att and
            left[x].occluded==right[x].occluded and
            left[x].p.shape==right[x].p.shape and np.allclose(left[x].p,right[x].p,atol=.01,rtol=0)
            for x in left)
        row('keep' if same else 'edit',k,l,v)
    for k in A:
        if k not in linkedA:row('delete',k,None)
    for k in B:
        if k not in linkedB:row('missed_candidate',None,k)
    idx=sorted(A,key=lambda k:int(k[1]))[:10]
    top=collections.Counter(d["status"] for d in changes if (d["label"],d["before_id"]) in idx)
    stats=collections.Counter(x["status"] for x in changes)
    # A disappearing ID followed by an overlapping new ID is a review candidate, not a counted true switch.
    id_candidates=[]
    prev={}
    for f,line in enumerate(F):
        now={(x.label,x.id):x for x in line if x.label in scope}
        old=[prev[k] for k in sorted(prev.keys()-now.keys())]
        new=[now[k] for k in sorted(now.keys()-prev.keys())]
        hits,_,_=greedy(old,new,lambda x,y:iou(x,y) if x.label==y.label else 0,.5)
        for x,y,v in hits:
            id_candidates.append(dict(frame=f,label=x.label,before_id=x.id,after_id=y.id,iou=v))
        prev=now
    result=dict(scope=sorted(scope),mode="declared_same_ids" if a.same_ids else "geometry_over_union_of_frames",track_iou=a.track_iou,
       compared_before=len(A),compared_after=len(B),counts={k:stats[k] for k in ('keep','edit','delete','missed_candidate')},
       first_10_prelabel={k:top[k] for k in ('keep','edit','delete')},first_10_n=len(idx),
       first_10_rates={k:top[k]/len(idx) for k in ('keep','edit','delete')},
       id_switch_candidates_before=id_candidates,matches=changes,miss_examples=[d for d in changes if d["status"]=="missed_candidate"][:3])
    save(a.out,result);csvout(Path(a.out).with_name(Path(a.out).stem+"_tracks.csv"),changes)
    print(result["counts"])

def gold(a):
    G,mg=at(a.gold);P=[]
    for who,path in a.annotator:
        F,m=at(path)
        P.append(pair(a.clip,"team-gold",who,G,F,mg,m,a.iou))
    save(a.out,dict(clip=a.clip,iou=a.iou,comparisons=P))
    csvout(Path(a.out).with_name(Path(a.out).stem+"_per_class.csv"),[x for p in P for x in p["classes"]])

def qc(a):
    F,m=at(a.xml)
    warn=[]
    prev={}
    for f,shapes in enumerate(F):
        now={}
        for s in shapes:
            if s.kind=="box":
                h=float(s.p[1,1]-s.p[0,1]); w=float(s.p[1,0]-s.p[0,0])
                if h<=0 or w<=0:warn.append([f,s.label,s.id,"GEOMETRY_INVALID","Hộp không có diện tích"])
                elif h<a.min_box_height:warn.append([f,s.label,s.id,"GUIDELINE_MIN_HEIGHT",round(h,2)])
            if np.min(s.p)<0 or (a.width and np.max(s.p[:,0])>a.width) or (a.height and np.max(s.p[:,1])>a.height):
                warn.append([f,s.label,s.id,"GEOMETRY_OUT_OF_FRAME","Kiểm kích thước ảnh thật"])
            key=(s.label,s.id)
            if m["type"]=="Track" and s.kind in ('polygon','polyline') and key in prev:
                p=prev[key]
                if p.kind==s.kind:
                    step=float(np.linalg.norm(sample(s.p,32,s.kind=='polygon').mean(0)-sample(p.p,32,s.kind=='polygon').mean(0)))
                    if step>a.jump_px:warn.append([f,s.label,s.id,"QCV-23_CANDIDATE",round(step,2)])
            now[key]=s
        prev=now
    if m["type"]=="Track":
        for label,id,k,f,x,y,z in flicker(F):
            warn.append([f,label,id,"QCV-22_CANDIDATE",f"{k}: {x} -> {y} -> {z}"])
        status="screen_only; xem video để xác nhận chuyển động thật, flicker, ID và occlusion"
    else: status="Không có track; không đánh giá thời gian."
    save(a.out,dict(clip=a.clip,xml=Path(a.xml).name,summary=m,n_annotations=sum(map(len,F)),status=status,
         candidates=[dict(clip=a.clip,frame=f,label=l,id=t,code=c,evidence=v) for f,l,t,c,v in warn]))
    csvout(Path(a.out).with_name(Path(a.out).stem+"_candidates.csv"),
           [dict(clip=a.clip,frame=f,label=l,id=t,code=c,evidence=v) for f,l,t,c,v in warn])
    print("Số cờ cần đọc:",len(warn))
