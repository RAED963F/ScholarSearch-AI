# ScholarSearch AI

Local research-document retrieval with page-linked evidence for PDF, TXT and Markdown. The core provides lexical and latent-semantic retrieval; an optional model enables dense embeddings.

Version 0.1.0 · Python · FastAPI · local browser dashboard · CLI

## Quick start on Windows
Python 3.11; CPU default. For dense embeddings install requirements-ai.txt and set SCHOLAR_EMBED_MODEL to the folder of a trusted local sentence-transformers model.

Double-click `run_windows.bat` and open http://127.0.0.1:8012, or from PowerShell in this repository:
```powershell
py -3.11 -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn app.api:app --host 127.0.0.1 --port 8012
```
On Linux/macOS, substitute python3 and .venv/bin/python.

### Optional dense retrieval
```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-ai.txt
$env:SCHOLAR_EMBED_MODEL = "C:\Models\multilingual-embedding-model"
.\.venv\Scripts\python.exe -m uvicorn app.api:app --host 127.0.0.1 --port 8012
```
Select Dense embedding model. Supply your own downloaded, license-compatible multilingual model directory. Start with a compact model; RTX 4050 has 6 GB VRAM and a small model or CPU may be preferable. Core search does not need GPU.


## Use the application

Upload up to 10 documents, enter a question, choose retrieval method and inspect ranked excerpts with document/page references. Click Try sample without uploading files. Reports export as JSON.

## CLI / reproducible example

Activate your virtual environment or replace python with its executable.
```text
python -m app.cli demo/vision-notes.pdf demo/media-notes.pdf --query "image quality and person re-identification" --out demo/report.json
```

## Actual example results

Two original synthetic research-note PDFs, each with two pages. For the supplied query the actual top result is vision-notes.pdf, page 1, score 0.60546. See demo/report.json. This is not a real-paper retrieval benchmark.

## Architecture and methods

```mermaid
flowchart LR
  A[Local input / sample] --> B[Web UI / CLI]
  B --> C[Validation and processing]
  C --> D[Analysis or inference]
  D --> E[Structured report]
  E --> F[Dashboard / JSON export]
```

Extract per-page PDF text with pypdf, split into overlapping 180-word windows with stride 140, preserve document/page provenance. Baseline combines TF-IDF cosine (75%) with nonnegative truncated-SVD latent similarity (25%) where enough dimensions exist. Optional dense mode uses locally supplied sentence-transformers normalized embeddings and cosine. It is an extractive retrieval assistant, not a generative RAG answer system: it does not fabricate a synthesized answer.

- app/core.py — processing and validation
- app/api.py — FastAPI endpoints
- app/cli.py — command-line entry point
- static/ — frontend HTML, CSS and JavaScript
- demo/ — original fixtures and generated reports
- tests/ — automated tests
- docs/ — Russian project description and Arabic GitHub setup

## API

Open http://127.0.0.1:8012/docs. POST /api/search multipart files, query, mode, k; GET /api/demo?query=... runs the included PDF example.

## Testing

```text
python -m pip install -r requirements-dev.txt
python -m unittest discover -s tests -v
```

6 automated core/API tests passed on Linux with Python 3.12. JavaScript syntax checked with Node. The browser UI was not visually verified because the environment's Chromium executable is unavailable. Windows and GPU execution were not verified. The GitHub Actions workflow is supplied but has not yet run on GitHub.

## Scope and limitations

15 MiB per file, 200 pages per PDF, 2500 indexed passages, 20 returned hits. Encrypted PDFs and scanned PDFs without extractable text are unsupported; OCR is not provided. Dense embedding model inference was not tested here. Passage scores are not probabilities.

This is an initial local research/engineering application, not a production hosted service. Keep it bound to 127.0.0.1 and process only trusted, authorized inputs. Do not publish private documents, media, model checkpoints or personal data. No authentication or production request isolation is provided.

## License

MIT for original code. Dependencies and external models/checkpoints retain their own licenses.
