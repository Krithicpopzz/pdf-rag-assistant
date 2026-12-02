import streamlit as st
from rag_engine import ask_question, index_pdf, reset_collection

st.set_page_config(page_title="PDF RAG Assistant", page_icon="📄")
st.title("📄 Chat with Your PDF")

# 1. Initialize session state variables
if "messages" not in st.session_state:
    st.session_state.messages = []
if "indexed_file" not in st.session_state:
    st.session_state.indexed_file = None

# 2. Sidebar for uploading PDFs
with st.sidebar:
    st.header("Upload Document")
    uploaded_file = st.file_uploader("Choose a PDF file", type="pdf")

    if uploaded_file is not None:
        if st.session_state.indexed_file != uploaded_file.name:
            with st.spinner(f"Reading & indexing {uploaded_file.name}..."):
                reset_collection()
                pages, chunks = index_pdf(uploaded_file)
                st.session_state.indexed_file = uploaded_file.name
                st.session_state.messages = []
            st.success(f"Indexed {pages} pages ({chunks} chunks)!")
        else:
            st.info(f"Active PDF: **{uploaded_file.name}**")

# 3. Display existing chat history (including source expanders)
for msg in st.session_state.messages:
    with st.chat_message(msg["role"]):
        st.markdown(msg["content"])
        if "sources" in msg:
            with st.expander("🔍 View Retrieved Chunks"):
                for s in msg["sources"]:
                    st.markdown(f"**Page {s['page']}**")
                    st.caption(s["text"])
                    st.divider()

# 4. Handle new user questions
if prompt := st.chat_input("Ask a question about your PDF..."):
    if st.session_state.indexed_file is None:
        st.warning("Please upload a PDF in the sidebar first.")
    else:
        st.session_state.messages.append({"role": "user", "content": prompt})
        with st.chat_message("user"):
            st.markdown(prompt)

        with st.chat_message("assistant"):
            with st.spinner("Searching document..."):
                answer, sources = ask_question(prompt)
                pages = sorted({s["page"] for s in sources})
                full_reply = f"{answer}\n\n*Sources: Pages {', '.join(map(str, pages))}*"
                st.markdown(full_reply)

                with st.expander("🔍 View Retrieved Chunks"):
                    for s in sources:
                        st.markdown(f"**Page {s['page']}**")
                        st.caption(s["text"])
                        st.divider()

        st.session_state.messages.append(
            {"role": "assistant", "content": full_reply, "sources": sources}
        )
