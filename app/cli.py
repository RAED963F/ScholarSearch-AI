import argparse,json
from pathlib import Path
from .core import passages,search
if __name__=="__main__":
 p=argparse.ArgumentParser();p.add_argument("documents",nargs="+",type=Path);p.add_argument("--query",required=True);p.add_argument("--mode",choices=["hybrid","dense"],default="hybrid");p.add_argument("--out",type=Path,required=True);a=p.parse_args()
 r=search([c for doc in a.documents for c in passages(doc.name,doc.read_bytes())],a.query,mode=a.mode)
 a.out.write_text(json.dumps(r,ensure_ascii=False,indent=2),encoding="utf-8")
