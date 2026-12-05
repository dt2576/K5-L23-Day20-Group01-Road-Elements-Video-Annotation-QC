import argparse,sys,subprocess
from tasks import iaa,prelabel,gold,qc
from data_tools import cut,check,contact

def parser():
    p=argparse.ArgumentParser(description="Day 20: cắt ảnh, kiểm đầu vào, đo IAA và QC track")
    s=p.add_subparsers(dest="task",required=True)
    q=s.add_parser("cut",help="Task 0: cắt 20 ảnh từ video cục bộ đã có quyền")
    q.add_argument("--sources",required=True);q.add_argument("--raw",required=True);q.add_argument("--frames",required=True)
    q.add_argument("--mode",choices=["original","already-cut"],required=True)
    q.add_argument("--prefix",default="nhom1");q.add_argument("--only",nargs="+");q.set_defaults(run=cut)
    q=s.add_parser("check",help="Task 0/6: kiểm nguồn và ảnh")
    q.add_argument("--sources",required=True);q.add_argument("--frames",required=True);q.add_argument("--prefix")
    q.add_argument("--out",required=True);q.set_defaults(run=check)
    q=s.add_parser("contact",help="Task 0: contact sheet nội bộ")
    q.add_argument("--frames",required=True);q.add_argument("--only",nargs="+");q.add_argument("--out",required=True);q.set_defaults(run=contact)
    q=s.add_parser("prelabel",help="Task 2: đếm giữ/sửa/xóa/bỏ sót theo track")
    q.add_argument("--before",required=True);q.add_argument("--after",required=True)
    q.add_argument("--label",action="append");q.add_argument("--same-ids",action="store_true");q.add_argument("--track-iou",type=float,default=.35)
    q.add_argument("--out",required=True);q.set_defaults(run=prelabel)
    q=s.add_parser("iaa",help="Task 4/6: so c01/c02 giữa những người gán")
    q.add_argument("--c01",nargs=2,action="append",required=True,metavar=("NAME","XML"));q.add_argument("--c02",nargs=2,action="append",required=True,metavar=("NAME","XML"))
    q.add_argument("--round",required=True);q.add_argument("--iou",type=float,default=.5);q.add_argument("--out",required=True);q.set_defaults(run=iaa)
    q=s.add_parser("qc",help="Task 3/6: sàng lọc track trước khi xem CVAT")
    q.add_argument("--clip",required=True);q.add_argument("--xml",required=True);q.add_argument("--jump-px",type=float,default=10)
    q.add_argument("--min-box-height",type=float,default=15);q.add_argument("--width",type=int,default=1280);q.add_argument("--height",type=int)
    q.add_argument("--out",required=True);q.set_defaults(run=qc)
    q=s.add_parser("gold",help="Task 6: so các bản với team-gold đã chốt")
    q.add_argument("--clip",required=True);q.add_argument("--gold",required=True)
    q.add_argument("--annotator",nargs=2,action="append",required=True,metavar=("NAME","XML"));q.add_argument("--iou",type=float,default=.5)
    q.add_argument("--out",required=True);q.set_defaults(run=gold)
    return p

if __name__=="__main__":
    p=parser();a=p.parse_args()
    for k in ("iou","track_iou"):
        if hasattr(a,k) and not 0<getattr(a,k)<=1:p.error(k+" phải thuộc (0, 1].")
    try:a.run(a)
    except (OSError,ValueError,AssertionError,subprocess.CalledProcessError) as e:sys.exit("Lỗi đầu vào hoặc xử lý: "+(str(e) or "kiểm XML theo định dạng CVAT và phạm vi frame 0–19"))
