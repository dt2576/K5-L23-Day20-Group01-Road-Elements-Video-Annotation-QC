from pathlib import Path
import csv,json,math,subprocess,sys,tempfile,shutil
import xml.etree.ElementTree as ET
from cvat import greedy,kappa,flicker,Shape,np

def make_xml(p,tracks):
    root=ET.Element("annotations"); ET.SubElement(root,"version").text="1.1"
    meta=ET.SubElement(root,"meta");job=ET.SubElement(meta,"job")
    for k,v in {"size":"20","start_frame":"0","stop_frame":"19"}.items():ET.SubElement(job,k).text=v
    ls=ET.SubElement(job,"labels")
    for n in ("traffic_light","traffic_sign","lane","drivable","crosswalk"):ET.SubElement(ET.SubElement(ls,"label"),"name").text=n
    for tid,colors,dx in tracks:
        tr=ET.SubElement(root,"track",id=str(tid),label="traffic_light",source="manual")
        for f in range(20):
            col=colors[min(f,len(colors)-1)]
            b=ET.SubElement(tr,"box",frame=str(f),outside="0",occluded="0",keyframe="1",xtl=str(20+dx),ytl="20",xbr=str(42+dx),ybr="42")
            ET.SubElement(b,"attribute",name="color").text=col
    ET.ElementTree(root).write(p,encoding="utf-8",xml_declaration=True)

def run(*args):
    subprocess.run([sys.executable,str(Path(__file__).with_name("day20.py")),*map(str,args)],check=True,stdout=subprocess.DEVNULL)
def read(p):
    return json.loads(p.read_text(encoding="utf-8"))

if __name__ == "__main__":
    # Tay: 1 cặp, A có thêm 1, B có thêm 1 -> F1 = 2/(2+1+1)=0.5.
    pairs,oa,ob=greedy([1,2],[2,3],lambda a,b:int(a==b),.5)
    assert (len(pairs),oa,ob,2*len(pairs)/(2*len(pairs)+oa+ob))==(1,1,1,.5)
    assert abs(kappa([("r","r"),("g","g"),("r","g"),("g","r")])[0])<1e-9
    frames=[[] for _ in range(20)]
    for i,c in enumerate(("red","green","red")):
        frames[i]=[Shape("traffic_light","box","0",np.array([[1,1],[25,25]]),{"color":c})]
    assert flicker(frames)==[["traffic_light","0","color",1,"red","green","red"]]
    with tempfile.TemporaryDirectory(prefix="day20-test-") as td:
        d=Path(td);a=d/"a.xml";b=d/"b.xml";c=d/"c.xml";f=d/"f.json"
        make_xml(a,[(0,["red"],0),(1,["red"],80)])
        make_xml(b,[(0,["red"],0),(2,["green"],140)])
        make_xml(c,[(0,["red","green","red"],0)])
        run("iaa","--c01","A",a,"--c01","B",b,"--c02","A",a,"--c02","B",b,"--round","synthetic","--out",f)
        assert math.isclose(read(f)["f1_micro"],.5)
        run("prelabel","--before",a,"--after",b,"--same-ids","--label","traffic_light","--out",f)
        assert read(f)["counts"]==dict(keep=1,edit=0,delete=1,missed_candidate=1)
        run("prelabel","--before",a,"--after",c,"--label","traffic_light","--out",f)
        assert read(f)["counts"]==dict(keep=0,edit=1,delete=1,missed_candidate=0)
        run("qc","--clip","c03","--xml",c,"--out",f)
        assert any(x["code"]=="QCV-22_CANDIDATE" for x in read(f)["candidates"])
        run("gold","--clip","c01","--gold",a,"--annotator","B",b,"--out",f)
        assert math.isclose(read(f)["comparisons"][0]["f1_micro"],.5)
        if shutil.which("ffmpeg") and shutil.which("ffprobe"):
            raw=d/"raw";raw.mkdir();fr=d/"frames"
            subprocess.run(["ffmpeg","-loglevel","error","-f","lavfi","-i","testsrc2=size=1280x720:rate=5","-t","4","-c:v","mpeg4",str(raw/"test.mp4")],check=True)
            s=d/"sources.csv"
            with s.open("w",encoding="utf-8",newline="") as hf:
                w=csv.writer(hf);w.writerow(["clip_id","video_file","source_type","url_or_owner","licence_or_consent","start_time"])
                w.writerow(["c01","test.mp4","synthetic_test_only","unit test","fixture; not lab data","00:00:00"])
            run("cut","--sources",s,"--raw",raw,"--frames",fr,"--mode","original")
            run("check","--sources",s,"--frames",fr,"--prefix","nhom1","--out",f)
            assert read(f)["summary"][0]["frames"]==20 and read(f)["summary"][0]["unique_sha256"]==20
            assert all(x["clip"]!="c01" for x in read(f)["flags"])
            run("contact","--frames",fr,"--out",d/"sheet.jpg")
            assert (d/"sheet.jpg").exists()
            print("PASS cut / check / contact (video test)")
        else:
            print("SKIP cut / check / contact (thiếu ffmpeg)")
    print("PASS IAA/F1, kappa, flicker, prelabel và team-gold (fixture tự kiểm, không dùng để nộp dữ liệu)")
