# 📄 PDF RAG Assistant

An end-to-end Retrieval-Augmented Generation (RAG) web application built from scratch using Python, Streamlit, ChromaDB, and Groq.

## Architecture
1. **Ingestion (`rag_engine.py`):** Extracts text page-by-page using `pypdf` and splits it into overlapping 1,000-character chunks with page metadata.
2. **Vector Storage (`ChromaDB`):** Stores document chunks and embeddings locally in a persistent `./chroma_db` directory.
3. **Retrieval & Grounded Generation (`Groq`):** Retrieves the top 6 most relevant chunks via semantic search and uses `openai/gpt-oss-20b` to generate answers with page citations.
4. **Interactive UI (`main.py`):** Built with Streamlit, featuring PDF upload, chat history, and an expandable retrieved-chunk inspector.

## Setup & Run

python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
echo 'GROQ_API_KEY=your_groq_api_key' > .env
streamlit run main.py
