# VoiceQA Agent — Voice-Powered Document Q&A

A full-stack AI agent that lets you ask questions about any PDF document
**by voice or text** and hear the answer spoken back to you.

```
Voice Input
     │
     ▼
Web Speech API ── Speech-to-Text (browser-native)
     │
     ▼
Flask Backend ── RAG Pipeline
     │  ├─ PyPDF2    → extract text from PDF
     │  ├─ sentence-transformers → embed chunks
     │  ├─ FAISS     → cosine similarity search
     │  └─ Top-K retrieval → build answer context
     │
     ▼
gTTS ── Google Text-to-Speech → MP3
     │
     ▼
Spoken Answer + Text in Browser
```

---

## Tech Stack

| Layer | Technology |
|---|---|
| Web framework | Flask 3 |
| PDF parsing | PyPDF2 |
| Embeddings | sentence-transformers (`all-MiniLM-L6-v2`) |
| Vector search | FAISS (CPU) |
| Text-to-speech | gTTS |
| Speech-to-text | Web Speech API (browser) |
| Frontend | Vanilla JS + CSS (no framework) |

---

## Quick Start

### 1. Install dependencies
```bash
pip install -r requirements.txt
```

### 2. Add your PDF
Place your document as `knowledge.pdf` in the project root.

Or generate a sample PDF (requires `fpdf2`):
```bash
pip install fpdf2
python create_sample_pdf.py
```

### 3. Run the app
```bash
python app.py
```

Open **http://localhost:5000** in your browser.

---

## Project Structure

```
voice_qa_agent/
├── app.py                  # Flask backend — RAG pipeline + gTTS
├── knowledge.pdf           # Your document (add this)
├── requirements.txt
├── create_sample_pdf.py    # Helper to generate a test PDF
├── templates/
│   └── index.html          # Single-page frontend
└── static/
    └── audio/              # Auto-generated MP3 responses
```

---

## How It Works

### 1. PDF Ingestion & Chunking
`PyPDF2` extracts all text from the PDF. The text is split into
overlapping sentence-windows (5 sentences, 2-sentence overlap) so
context is never cut off at chunk boundaries.

### 2. Embedding & Indexing
Every chunk is encoded with `all-MiniLM-L6-v2` (a fast 384-dim
sentence-transformer). The embeddings are L2-normalised and stored in a
FAISS `IndexFlatIP` (inner-product = cosine similarity on unit vectors).

### 3. Retrieval-Augmented Generation (RAG)
The user's question is embedded with the same model. FAISS returns the
Top-3 most similar chunks. If the best similarity is below 0.25, the
agent admits it cannot find a confident answer (instead of hallucinating).
Otherwise the top chunks are concatenated into the spoken/text answer.

### 4. Text-to-Speech
The answer string is sent to `gTTS`, which returns an MP3 file. The file
is served from `/audio/<filename>` and auto-played in the browser.

### 5. Voice Input
The browser's `Web Speech API` (`SpeechRecognition`) converts the
microphone input to text in real time. The final transcript is sent to
`/ask` exactly like a typed question.

---

## API Reference

### `POST /ask`
```json
// Request
{ "question": "What is RAG?" }

// Response
{
  "question": "What is RAG?",
  "answer":   "RAG combines a retrieval system …",
  "confidence": 78.4,
  "audio_url": "/audio/abc123.mp3"
}
```

### `POST /reload`
Re-indexes `knowledge.pdf` without restarting the server.
```json
{ "status": "ok", "chunks": 42 }
```

---

## Configuration (app.py constants)

| Constant | Default | Description |
|---|---|---|
| `CHUNK_SIZE` | 5 | Sentences per chunk |
| `CHUNK_OVERLAP` | 2 | Sentences shared between chunks |
| `TOP_K` | 3 | Retrieved chunks per query |
| `MIN_SIMILARITY` | 0.25 | Minimum cosine score to return an answer |

---

## Browser Compatibility

The Web Speech API is supported in **Chrome** and **Edge**.
Firefox users can still type questions manually.
