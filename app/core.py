"""Local retrieval with page provenance. Optional dense embeddings, no invented answers."""
from io import BytesIO
from pathlib import Path
import os,re
import numpy as np
from pypdf import PdfReader
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.decomposition import TruncatedSVD
from sklearn.preprocessing import normalize
from sklearn.metrics.pairwise import cosine_similarity
def passages(name,data):
    if len(data)>15*1024*1024:raise ValueError("File exceeds 15 MiB.")
    suffix=Path(name).suffix.lower()
    if suffix==".pdf":
        reader=PdfReader(BytesIO(data))
        if reader.is_encrypted:raise ValueError("Encrypted PDF unsupported.")
        if len(reader.pages)>200:raise ValueError("PDF exceeds 200 pages.")
        pages=[page.extract_text() or "" for page in reader.pages]
    elif suffix in {".txt",".md"}:pages=[data.decode("utf-8-sig")]
    else:raise ValueError("Only PDF, TXT and MD are supported.")
    result=[]
    for page,text in enumerate(pages,1):
        words=text.split()
        for start in range(0,len(words),140):
            chunk=" ".join(words[start:start+180])
            if chunk:result.append({"document":Path(name).name,"page":page,"passage":chunk,"word_start":start})
            if len(result)>1500:raise ValueError("Too many passages.")
    return result
def search(chunks,query,k=5,mode="hybrid"):
    if not query.strip() or len(query)>1000:raise ValueError("Query must have 1–1000 characters.")
    if not 1<=k<=20 or not 1<=len(chunks)<=2500:raise ValueError("Invalid passage count or result limit.")
    corpus=[c["passage"] for c in chunks]
    if mode=="dense":
        model_path=os.getenv("SCHOLAR_EMBED_MODEL","")
        if not model_path or not Path(model_path).is_dir():raise ValueError("Set SCHOLAR_EMBED_MODEL to a local sentence-transformers model folder.")
        try:from sentence_transformers import SentenceTransformer
        except ImportError as e:raise ValueError("Install requirements-ai.txt for dense mode.") from e
        m=SentenceTransformer(model_path,local_files_only=True)
        emb=m.encode(corpus+[query],normalize_embeddings=True)
        score=emb[:-1]@emb[-1];method="Local dense sentence embeddings / cosine"
    elif mode=="hybrid":
        vec=TfidfVectorizer(token_pattern=r"(?u)\b\w+\b",ngram_range=(1,2),max_features=30000,sublinear_tf=True)
        x=vec.fit_transform(corpus);q=vec.transform([query]);lex=cosine_similarity(q,x)[0]
        dims=min(64,x.shape[0]-1,x.shape[1]-1)
        if dims>=2 and q.nnz:
            svd=TruncatedSVD(n_components=dims,random_state=42)
            lat=normalize(svd.fit_transform(x));ql=normalize(svd.transform(q))
            latent=(lat@ql.T).ravel()
            score=.75*lex+.25*np.maximum(latent,0)
        else:score=lex
        method="TF-IDF + latent semantic analysis (corpus-local hybrid)"
    else:raise ValueError("Unknown search mode.")
    order=np.argsort(-score,kind="stable")[:k]
    hits=[{**chunks[i],"score":round(float(score[i]),5)} for i in order if score[i]>1e-8]
    return {"query":query,"method":method,"indexed_passages":len(chunks),"results":hits,"answer_mode":"Extractive evidence: inspect passages and original pages; no generated claim."}
