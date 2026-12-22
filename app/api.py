from pathlib import Path
from fastapi import FastAPI, HTTPException, UploadFile, File, Form
from fastapi.responses import FileResponse
from fastapi.staticfiles import StaticFiles
from pydantic import BaseModel
ROOT=Path(__file__).resolve().parents[1]
app=FastAPI(title='ScholarSearch AI',version="0.1.0")
app.mount("/static",StaticFiles(directory=ROOT/"static"),name="static")
@app.get("/",include_in_schema=False)
def home(): return FileResponse(ROOT/"static"/"index.html")
@app.get("/health")
def health(): return {"status":"ok"}

from .core import passages,search
@app.post("/api/search")
def run(files:list[UploadFile]=File(...),query:str=Form(...),mode:str=Form("hybrid"),k:int=Form(5)):
    try:
        if not 1<=len(files)<=10:raise ValueError("Upload 1–10 documents.")
        chunks=[]
        for f in files:
            try:chunks.extend(passages(f.filename or "doc.txt",f.file.read(15*1024*1024+1)))
            finally:f.file.close()
        if not chunks:raise ValueError("No extractable text. Scanned PDFs require OCR first.")
        return search(chunks,query,k,mode)
    except Exception as exc:raise HTTPException(400,str(exc)[:300])
@app.get("/api/demo")
def demo(query:str="image quality and person re-identification"):
    paths=sorted((ROOT/"demo").glob("*.pdf"))
    return search([c for p in paths for c in passages(p.name,p.read_bytes())],query)
