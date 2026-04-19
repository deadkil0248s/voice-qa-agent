import os
import uuid
import numpy as np
import faiss
from flask import Flask, request, jsonify, render_template, send_file
from gtts import gTTS
import PyPDF2
from sentence_transformers import SentenceTransformer

app = Flask(__name__)

AUDIO_DIR = os.path.join("static", "audio")
os.makedirs(AUDIO_DIR, exist_ok=True)

PDF_PATH = "knowledge.pdf"
CHUNK_SIZE = 5          # sentences per chunk
CHUNK_OVERLAP = 2       # sentences shared between adjacent chunks
TOP_K = 3               # how many chunks to retrieve
MIN_SIMILARITY = 0.25   # cosine threshold below which we admit ignorance

# ---------------------------------------------------------------------------
# PDF loading & chunking
# ---------------------------------------------------------------------------

def load_pdf_text(path: str) -> str:
    text = []
    with open(path, "rb") as f:
        reader = PyPDF2.PdfReader(f)
        for page in reader.pages:
            page_text = page.extract_text()
            if page_text:
                text.append(page_text.strip())
    return "\n".join(text)


def split_into_sentences(text: str) -> list[str]:
    import re
    # Split on sentence-ending punctuation followed by whitespace or end-of-string
    raw = re.split(r'(?<=[.!?])\s+', text)
    # Drop empty or very short fragments
    return [s.strip() for s in raw if len(s.strip()) > 10]


def build_chunks(sentences: list[str]) -> list[str]:
    chunks = []
    step = CHUNK_SIZE - CHUNK_OVERLAP
    for i in range(0, len(sentences), step):
        chunk = " ".join(sentences[i : i + CHUNK_SIZE])
        if chunk:
            chunks.append(chunk)
    return chunks


# ---------------------------------------------------------------------------
# Vector index
# ---------------------------------------------------------------------------

print("Loading sentence-transformer model …")
_model = SentenceTransformer("all-MiniLM-L6-v2")

_chunks: list[str] = []
_index: faiss.IndexFlatIP | None = None


def build_index():
    global _chunks, _index

    if not os.path.exists(PDF_PATH):
        print(f"[WARN] '{PDF_PATH}' not found — knowledge base is empty.")
        _chunks = []
        _index = None
        return

    raw_text = load_pdf_text(PDF_PATH)
    sentences = split_into_sentences(raw_text)
    _chunks = build_chunks(sentences)

    if not _chunks:
        print("[WARN] No usable text extracted from PDF.")
        _index = None
        return

    embeddings = _model.encode(_chunks, normalize_embeddings=True, show_progress_bar=True)
    dim = embeddings.shape[1]
    _index = faiss.IndexFlatIP(dim)       # Inner-product on L2-normalised vecs = cosine sim
    _index.add(np.array(embeddings, dtype="float32"))
    print(f"[INFO] Index built: {len(_chunks)} chunks, dim={dim}")


build_index()


# ---------------------------------------------------------------------------
# RAG retrieval
# ---------------------------------------------------------------------------

def retrieve_answer(question: str) -> tuple[str, float]:
    """Return (answer_text, best_similarity_score)."""
    if _index is None or not _chunks:
        return "No knowledge base loaded. Please add a PDF named 'knowledge.pdf'.", 0.0

    q_emb = _model.encode([question], normalize_embeddings=True)
    distances, indices = _index.search(np.array(q_emb, dtype="float32"), TOP_K)

    best_score = float(distances[0][0])
    if best_score < MIN_SIMILARITY:
        return (
            "I couldn't find a confident answer in the document. "
            "Please try rephrasing your question.",
            best_score,
        )

    # Combine the top-k chunks to form a richer context answer
    top_chunks = [_chunks[idx] for idx in indices[0] if idx < len(_chunks)]
    answer = " ".join(top_chunks)
    return answer, best_score


# ---------------------------------------------------------------------------
# Text-to-speech
# ---------------------------------------------------------------------------

_last_audio_path: str = ""


def text_to_speech(text: str) -> str:
    filename = f"{uuid.uuid4().hex}.mp3"
    filepath = os.path.join(AUDIO_DIR, filename)
    tts = gTTS(text=text, lang="en", slow=False)
    tts.save(filepath)
    return filepath


# ---------------------------------------------------------------------------
# Routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    return render_template("index.html")


@app.route("/ask", methods=["POST"])
def ask():
    global _last_audio_path

    data = request.get_json(force=True)
    question = (data.get("question") or "").strip()

    if not question:
        return jsonify({"error": "Question cannot be empty."}), 400

    answer, score = retrieve_answer(question)

    # Generate spoken audio
    audio_path = text_to_speech(answer)
    _last_audio_path = audio_path

    # Clean up old audio files (keep last 10)
    audio_files = sorted(
        [f for f in os.listdir(AUDIO_DIR) if f.endswith(".mp3")],
        key=lambda f: os.path.getmtime(os.path.join(AUDIO_DIR, f)),
    )
    for old_file in audio_files[:-10]:
        try:
            os.remove(os.path.join(AUDIO_DIR, old_file))
        except OSError:
            pass

    return jsonify({
        "question": question,
        "answer": answer,
        "confidence": round(score * 100, 1),
        "audio_url": f"/audio/{os.path.basename(audio_path)}",
    })


@app.route("/audio/<filename>")
def serve_audio(filename: str):
    filepath = os.path.join(AUDIO_DIR, filename)
    if not os.path.exists(filepath):
        return jsonify({"error": "Audio file not found."}), 404
    return send_file(filepath, mimetype="audio/mpeg")


@app.route("/reload", methods=["POST"])
def reload_index():
    build_index()
    return jsonify({"status": "ok", "chunks": len(_chunks)})


if __name__ == "__main__":
    app.run(debug=True, port=5000)
