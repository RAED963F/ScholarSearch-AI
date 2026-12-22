import unittest
from pathlib import Path
from fastapi.testclient import TestClient
from app.core import passages,search
from app.api import app
class Tests(unittest.TestCase):
 def test_page(self):
  chunks=passages("vision.pdf",Path("demo/vision-notes.pdf").read_bytes());self.assertEqual(len(chunks),2);self.assertEqual(chunks[1]["page"],2)
 def test_text(self):self.assertEqual(passages("a.txt",b"hello world")[0]["passage"],"hello world")
 def test_rank(self):
  chunks=[c for p in Path("demo").glob("*.pdf") for c in passages(p.name,p.read_bytes())];r=search(chunks,"image quality and blur");self.assertEqual(r["results"][0]["document"],"vision-notes.pdf")
 def test_empty(self):
  with self.assertRaises(ValueError):search([], "test")
 def test_api(self):
  c=TestClient(app);self.assertEqual(c.get("/api/demo").status_code,200);r=c.post("/api/search",files={"files":("a.txt",b"neural network research")},data={"query":"neural"});self.assertEqual(r.status_code,200);self.assertEqual(r.json()["results"][0]["page"],1)

 def test_web_assets(self):
  c=TestClient(app);self.assertEqual(c.get("/").status_code,200);self.assertEqual(c.get("/static/app.js").status_code,200);self.assertEqual(c.get("/health").json(),{"status":"ok"})
