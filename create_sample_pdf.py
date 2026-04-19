"""
Run this script once to generate a sample knowledge.pdf for testing.
Requires:  pip install fpdf2
"""
from fpdf import FPDF

CONTENT = [
    ("Artificial Intelligence Overview",
     "Artificial Intelligence (AI) is the simulation of human intelligence in machines. "
     "AI systems learn from data, identify patterns, and make decisions with minimal human intervention. "
     "Modern AI is broadly split into Narrow AI, which excels at specific tasks, and the theoretical "
     "General AI, which would match human cognitive abilities across any domain."),

    ("Machine Learning",
     "Machine Learning (ML) is a subset of AI that trains models on data rather than following "
     "hard-coded rules. Supervised learning uses labelled data; unsupervised learning finds hidden "
     "structure in unlabelled data; reinforcement learning trains agents through reward signals. "
     "Popular frameworks include TensorFlow, PyTorch, and scikit-learn."),

    ("Deep Learning",
     "Deep Learning uses multi-layered neural networks to learn hierarchical representations. "
     "Convolutional Neural Networks (CNNs) excel at image recognition. Recurrent Neural Networks "
     "(RNNs) and Transformers are the backbone of modern NLP. GPT and BERT are well-known "
     "Transformer models trained on massive text corpora."),

    ("Natural Language Processing",
     "Natural Language Processing (NLP) enables computers to understand, interpret, and generate "
     "human language. Key tasks include tokenisation, named-entity recognition, sentiment analysis, "
     "machine translation, and question answering. Large Language Models (LLMs) such as GPT-4 "
     "have pushed the state of the art dramatically since 2020."),

    ("Retrieval-Augmented Generation (RAG)",
     "RAG combines a retrieval system with a generative model. When a question is asked, relevant "
     "passages are first retrieved from a knowledge base using vector similarity search (e.g. FAISS). "
     "These passages are then fed as context to the language model, grounding the answer in facts "
     "rather than relying solely on parametric memory. RAG reduces hallucination and keeps answers "
     "up to date without full model retraining."),

    ("Vector Databases and FAISS",
     "Vector databases store high-dimensional embeddings and enable approximate nearest-neighbour "
     "search at scale. FAISS (Facebook AI Similarity Search) is a popular open-source library that "
     "supports both flat (exact) and quantised (approximate) indices. Sentence-transformers produce "
     "dense embeddings that capture semantic meaning, making cosine similarity a reliable relevance "
     "metric for document retrieval."),

    ("Text-to-Speech (TTS)",
     "Text-to-Speech technology converts written text into spoken audio. Google Text-to-Speech (gTTS) "
     "uses Google's online TTS API and supports dozens of languages. Modern neural TTS systems like "
     "WaveNet and Tacotron produce near-human quality speech. TTS is essential in accessibility tools, "
     "voice assistants, and AI agents that communicate verbally with users."),

    ("Speech Recognition",
     "Speech recognition (STT - Speech-to-Text) transcribes spoken audio into text. The Web Speech API "
     "provides in-browser STT powered by the device or cloud. Server-side alternatives include "
     "OpenAI Whisper, Google Speech-to-Text, and Mozilla DeepSpeech. Accuracy depends on audio "
     "quality, accent, and domain vocabulary."),

    ("Flask Web Framework",
     "Flask is a lightweight Python web framework ideal for building APIs and small web applications. "
     "It follows a micro-framework philosophy, providing routing, templating with Jinja2, and a "
     "development server. Extensions like Flask-RESTful and Flask-SQLAlchemy add optional features. "
     "Flask apps are deployed with WSGI servers such as Gunicorn or uWSGI in production."),

    ("Python for AI",
     "Python is the dominant language for AI and data science due to its readable syntax and "
     "rich ecosystem. Key libraries include NumPy for numerical computing, Pandas for data "
     "manipulation, Matplotlib for visualisation, and the aforementioned ML/DL frameworks. "
     "Virtual environments (venv, conda) and package managers (pip, poetry) keep dependencies "
     "isolated and reproducible."),
]


def create_pdf(output_path: str = "knowledge.pdf"):
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)
    pdf.add_page()

    pdf.set_font("Helvetica", "B", 20)
    pdf.set_text_color(60, 60, 180)
    pdf.cell(0, 12, "AI & Voice Agent - Knowledge Base", new_x="LMARGIN", new_y="NEXT", align="C")
    pdf.set_text_color(0, 0, 0)
    pdf.ln(4)

    for heading, body in CONTENT:
        pdf.set_font("Helvetica", "B", 13)
        pdf.set_fill_color(230, 230, 250)
        pdf.cell(0, 8, heading, new_x="LMARGIN", new_y="NEXT", fill=True)
        pdf.ln(1)
        pdf.set_font("Helvetica", "", 11)
        pdf.multi_cell(0, 7, body)
        pdf.ln(5)

    pdf.output(output_path)
    print(f"Sample PDF created: {output_path}")


if __name__ == "__main__":
    create_pdf()
