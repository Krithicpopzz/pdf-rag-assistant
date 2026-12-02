import chromadb
from dotenv import load_dotenv
from groq import Groq
from pypdf import PdfReader

load_dotenv()
groq_client = Groq()

chroma_client = chromadb.PersistentClient(path="./chroma_db")
collection = chroma_client.get_or_create_collection(name="dietary_guidelines")


def reset_collection():
    global collection
    chroma_client.delete_collection(name="dietary_guidelines")
    collection = chroma_client.get_or_create_collection(name="dietary_guidelines")


def index_pdf(pdf_file, chunk_size=1000, overlap=150):
    reader = PdfReader(pdf_file)
    documents, metadatas, ids = [], [], []

    chunk_id = 0
    for page_num, page in enumerate(reader.pages, start=1):
        text = page.extract_text() or ""
        for start in range(0, len(text), chunk_size - overlap):
            chunk_text = text[start : start + chunk_size].strip()
            if chunk_text:
                documents.append(chunk_text)
                metadatas.append({"page": page_num})
                ids.append(f"chunk_{chunk_id}")
                chunk_id += 1

    for i in range(0, len(documents), 100):
        collection.upsert(
            documents=documents[i : i + 100],
            metadatas=metadatas[i : i + 100],
            ids=ids[i : i + 100],
        )
    return len(reader.pages), len(documents)


def search_pdf(question, top_k=6):
    results = collection.query(query_texts=[question], n_results=top_k)
    return results["documents"][0], results["metadatas"][0]


def ask_question(question):
    docs, metas = search_pdf(question, top_k=6)

    sources = [
        {"page": meta["page"], "text": doc} for doc, meta in zip(docs, metas)
    ]
    context = "\n\n".join(
        f"[Page {item['page']}]: {item['text']}" for item in sources
    )

    response = groq_client.chat.completions.create(
        model="openai/gpt-oss-20b",
        messages=[
            {
                "role": "system",
                "content": (
                    "You are a helpful document assistant. Answer the user's question using ONLY "
                    "the provided context below. Always cite page numbers (e.g., Page 12). "
                    "If the context has partial information, summarize what is available clearly. "
                    "Only say 'I do not know based on the provided document' if the context is completely unrelated.\n\n"
                    f"Context:\n{context}"
                ),
            },
            {"role": "user", "content": question},
        ],
        temperature=0.2,
    )

    return response.choices[0].message.content, sources




if __name__ == "__main__":
    if collection.count() == 0:
        index_pdf("DietaryGuidelinesforIndia.pdf")

    answer, pages = ask_question("How much water or fluids should an adult drink daily?")
    print("Answer:\n", answer)
    print("\nCited Pages:", pages)
