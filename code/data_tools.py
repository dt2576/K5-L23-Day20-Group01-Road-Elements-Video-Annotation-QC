import csv,hashlib,re,shutil,subprocess,tempfile,urllib.parse,collections
from pathlib import Path
from PIL import Image,ImageDraw,ImageOps
from tasks import save,csvout

CLIPS={f"c{x:02}" for x in range(1,11)}
FRAME_EXT={".jpg",".jpeg",".png"}

def load_rows(path):
    with Path(path).open(encoding="utf-8-sig",newline="") as f:
        r=csv.DictReader(f)
        need={"clip_id","video_file","source_type","url_or_owner","licence_or_consent","start_time"}
        if not need<=set(r.fieldnames or []):raise ValueError("sources.csv thiếu cột: "+", ".join(sorted(need-set(r.fieldnames or []))))
        rows=list(r)
    return rows

def norm_url(s):
    t=urllib.parse.urlsplit(s)
    net=t.netloc.lower()
    if net in ["youtu.be","www.youtu.be"]:return "youtube:"+t.path.strip("/").split("/")[0]
    if net.removeprefix("www.").removeprefix("m.")=="youtube.com":
        vid=urllib.parse.parse_qs(t.query).get("v",[""])[0]
        if not vid and t.path.startswith(("/shorts/","/embed/")):vid=t.path.strip("/").split("/")[-1]
        if vid:return "youtube:"+vid
    return urllib.parse.urlunsplit((t.scheme.lower(),net,t.path.rstrip("/"),t.query,""))

def names(d):
    if not d.is_dir():return []
    files=[p for p in d.iterdir() if p.is_file() and p.suffix.lower() in FRAME_EXT]
    def index(p):
        m=re.search(r"(\d+)$",p.stem)
        return int(m.group()) if m else -1
    return sorted(files,key=lambda p:(index(p),p.name)),index

def check(a):
    rows=load_rows(a.sources);issues=[];summary=[];urls={};digests={}
    def flag(clip,code,status,detail):issues.append(dict(clip=clip,code=code,status=status,detail=detail))
    actual=[r["clip_id"].strip() for r in rows]
    if len(actual)!=10 or set(actual)!=CLIPS:
        flag("all","QCD-27","recheck","Cần đúng c01–c10, không trùng mã clip")
    for r in rows:
        c=r["clip_id"].strip()
        if c not in CLIPS:continue
        src=r["url_or_owner"].strip();lic=r["licence_or_consent"].strip();st=r["source_type"].strip()
        if not all([src,lic,st,r["start_time"].strip()]):
            flag(c,"QCD-25","hold","Thiếu loại nguồn, chủ/URL, quyền sử dụng hoặc mốc cắt")
        if "standard youtube license" in lic.lower():
            flag(c,"QCD-25","ineligible_as_recorded","Giấy phép YouTube chuẩn; cần căn cứ cho phép độc lập hoặc loại nguồn theo coach")
        if src.startswith(("http://","https://")):
            key=norm_url(src)
            if key in urls:flag(c,"QCD-25","recheck_original","Cùng URL video gốc với "+urls[key])
            else: urls[key]=c
        else:
            file=r["video_file"].strip()
            if st and file and file in urls:flag(c,"QCD-25","recheck_original","Cùng tên tệp nguồn với "+urls[file])
            if st and file:urls.setdefault(file,c)
        v=names(Path(a.frames)/c)
        if not v:
            flag(c,"QCD-27","recheck","Thiếu thư mục frame");continue
        fs,idx=v
        if len(fs)!=20 or [idx(p) for p in fs]!=list(range(1,21)):
            flag(c,"QCD-27","recheck","Cần 20 ảnh đánh số 001–020")
        sizes=set();own=set()
        for p in fs:
            if a.prefix and not re.fullmatch(re.escape(a.prefix+"_"+c+"_")+r"\d{3}\.jpg",p.name):
                flag(c,"QCD-27","recheck",f"Sai mẫu tên: {p.name}")
            try:
                with Image.open(p) as im:
                    im.verify()
                with Image.open(p) as im:
                    sizes.add(im.size)
                    if im.width!=1280:flag(c,"QCD-27","recheck",f"{p.name}: rộng {im.width} px")
                h=hashlib.sha256(p.read_bytes()).hexdigest()
                if h in digests:flag(c,"QCD-27","recheck",f"Trùng byte với {digests[h]}: {p.name}")
                else: digests[h]=c+"/"+p.name
                own.add(h)
            except OSError:
                flag(c,"QCD-27","recheck",f"Không đọc được {p.name}")
        summary.append(dict(clip=c,frames=len(fs),unique_sha256=len(own),sizes=sorted(sizes)))
    save(a.out,dict(summary=summary,flags=issues,scope="Ảnh + bảng nguồn; không xác nhận quyền pháp lý hoặc FPS từ JPG"))
    csvout(Path(a.out).with_name(Path(a.out).stem+"_flags.csv"),issues)
    print("Clip đã kiểm ảnh:",len(summary)," | Cờ:",len(issues))

def ffprobe(path):
    p=subprocess.run(["ffprobe","-v","error","-select_streams","v:0","-show_entries","stream=width,height","-of","csv=p=0",str(path)],check=True,capture_output=True,text=True)
    dim=p.stdout.strip().split(",")
    return tuple(map(int,dim[:2]))

def cut(a):
    if not re.fullmatch(r"[A-Za-z0-9_-]+",a.prefix):raise ValueError("prefix chỉ dùng chữ, số, _ hoặc -")
    raw=Path(a.raw).resolve(); out=Path(a.frames)
    rows=load_rows(a.sources);plan=[]
    if len({r["clip_id"].strip() for r in rows})!=len(rows):raise ValueError("Trùng mã clip")
    for r in rows:
        clip=r["clip_id"].strip()
        if a.only and clip not in a.only:continue
        if clip not in CLIPS:raise ValueError(f"Mã clip không hợp lệ: {clip}")
        if "standard youtube license" in r["licence_or_consent"].lower():
            raise ValueError(f"{clip}: bảng nguồn ghi giấy phép YouTube chuẩn; không cắt.")
        op=[r[x].strip() for x in ("video_file","url_or_owner","source_type","licence_or_consent","start_time")]
        if not all(op):raise ValueError(f"{clip}: chưa đủ tệp nguồn/quyền/mốc cắt.")
        p=(raw/op[0]).resolve()
        if not p.is_relative_to(raw) or not p.is_file():raise ValueError(f"{clip}: thiếu video cục bộ trong raw/.")
        start=op[4] if a.mode=="original" else "0"
        if not re.fullmatch(r"(?:\d+:\d{2}:\d{2}|\d+)(?:\.\d+)?",start):
            raise ValueError(f"{clip}: start_time dùng HH:MM:SS hoặc số giây.")
        target=out/clip
        if target.exists():raise ValueError(f"{target} đã tồn tại. Chọn thư mục mới, không ghi đè.")
        plan.append((clip,p,start,target))
    if not plan:raise ValueError("Không có clip được chọn.")
    if shutil.which("ffprobe") is None or shutil.which("ffmpeg") is None:raise ValueError("Cần ffmpeg và ffprobe trên PATH.")
    out.mkdir(parents=True,exist_ok=True)
    for clip,p,start,target in plan:
        wi,hi=ffprobe(p)
        if wi<hi or hi<720:raise ValueError(f"{clip}: video đầu vào không phải ngang và ≥720p.")
        with tempfile.TemporaryDirectory(dir=out,prefix=clip+"_") as tmp:
            d=Path(tmp)/clip;d.mkdir()
            cmd=["ffmpeg","-hide_banner","-loglevel","error","-nostdin","-ss",start,"-i",str(p),"-t","4","-vf","fps=5,scale=1280:-2","-frames:v","20","-q:v","2",str(d/(a.prefix+"_"+clip+"_%03d.jpg"))]
            subprocess.run(cmd,check=True)
            files=list(d.glob("*.jpg"))
            if len(files)!=20:raise ValueError(f"{clip}: chỉ cắt được {len(files)} ảnh, cần 20.")
            d.rename(target)
        print(clip,20,target)

def contact(a):
    fr=Path(a.frames);dst=Path(a.out);dst.parent.mkdir(parents=True,exist_ok=True)
    if dst.exists():raise ValueError("File contact sheet đã tồn tại; chọn đích mới.")
    thumbs=[]
    for c in sorted(CLIPS):
        if a.only and c not in a.only:continue
        v=names(fr/c)
        if v and v[0]:thumbs.append((c,*v))
    if not thumbs:raise ValueError("Không tìm thấy ảnh.")
    tw,th=206,129
    sheet=Image.new("RGB",(tw*5,(4*th+25)*len(thumbs)),"#141d24");d=ImageDraw.Draw(sheet)
    for block,(c,fs,idx) in enumerate(thumbs):
        base=block*(4*th+25);d.text((4,base+4),c,fill="white")
        for i,p in enumerate(fs[:20]):
            x=i%5*tw;y=base+25+i//5*th
            with Image.open(p) as im:
                tile=ImageOps.contain(im.convert("RGB"),(tw-3,th-16))
            sheet.paste(tile,(x+2,y))
            d.text((x+4,y+th-16),f"{idx(p):03}",fill="white")
    sheet.save(dst,quality=88);print(dst,"Nội bộ: không đăng ảnh chưa che dữ liệu cá nhân.")
