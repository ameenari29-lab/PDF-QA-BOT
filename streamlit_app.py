
import streamlit as st
from pypdf import PdfReader
from io import BytesIO
from google import genai
from pinecone import Pinecone
from dotenv import load_dotenv
import os
import hashlib

# ==================================
# PAGE CONFIGURATION
# ==================================

st.set_page_config(
    page_title="PDF Q&A Bot",
    page_icon="📚",
    layout="wide"
)

# ==================================
# LOAD API KEYS
# ==================================

load_dotenv()

gemini_api_key = os.getenv("GEMINI_API_KEY")
pinecone_api_key = os.getenv("PINECONE_API_KEY")

if not gemini_api_key or not pinecone_api_key:
    st.error("API keys not found. Please check your .env file.")
    st.stop()

# ==================================
# CONNECT GEMINI AND PINECONE
# ==================================

client = genai.Client(api_key=gemini_api_key)
pc = Pinecone(api_key=pinecone_api_key)
index = pc.Index("pdf-qa-index")

# ==================================
# SESSION STATE
# ==================================

if "processed_file_hash" not in st.session_state:
    st.session_state.processed_file_hash = None

if "processed_namespace" not in st.session_state:
    st.session_state.processed_namespace = None

if "messages" not in st.session_state:
    st.session_state.messages = []

# ==================================
# SIDEBAR
# ==================================

# ==================================
# SIDEBAR DESIGN
# ==================================

st.sidebar.markdown("""
<div style="
    background: linear-gradient(135deg, #8b5cf6, #6366f1);
    padding: 22px;
    border-radius: 15px;
    text-align: center;
    margin-bottom: 20px;
">
    <h2 style="color:white; margin:0;">
        📚 PDF Assistant
    </h2>
    <p style="color:#f5f3ff; margin-top:8px;">
        Your Personal AI Document Reader
    </p>
</div>
""", unsafe_allow_html=True)

st.sidebar.markdown("### ✨ Quick Actions")

if st.sidebar.button("🗑️ Clear Chat", use_container_width=True):
    st.session_state.messages = []
    st.rerun()

st.sidebar.divider()

st.sidebar.markdown("### 💡 How to use")

st.sidebar.markdown("""
1. Upload your PDF.
2. Click Process PDF.
3. Ask any question.
4. Get answers from your document.
""")

st.sidebar.divider()

st.sidebar.caption("Powered by Gemini AI + Pinecone")
st.sidebar.caption("Made with ❤️ using Streamlit")

# ==================================

# ==================================
# CUSTOM CSS DESIGN
# ==================================

st.markdown("""
<style>

.stApp {
    background: linear-gradient(135deg, #f8fafc, #ede9fe);
    color: #1e293b;
}

section[data-testid="stSidebar"] {
    background-color: #e9e7ff;
}

h1 {
    color: #5b21b6 !important;
    font-weight: 800;
}

h2, h3 {
    color: #4338ca !important;
}

p {
    color: #334155;
}

.stButton > button {
    background: linear-gradient(90deg, #8b5cf6, #6366f1);
    color: white;
    border: none;
    border-radius: 12px;
    padding: 10px 20px;
    font-weight: bold;
}

.stButton > button:hover {
    background: #6d28d9;
    color: white;
}

[data-testid="stChatMessage"] {
    background-color: #ffffff;
    border: 1px solid #e2e8f0;
    border-radius: 15px;
    padding: 12px;
    margin-bottom: 12px;
}

[data-testid="stFileUploader"] {
    background-color: #ffffff;
    border: 1px dashed #a78bfa;
    border-radius: 15px;
    padding: 15px;
}

</style>
""", unsafe_allow_html=True)


# ==================================
# MAIN INTERFACE
# ==================================

st.title("📚 Chat with Your PDF")


st.markdown("""
<div style="
    background: linear-gradient(120deg, #ede9fe, #dbeafe);
    padding: 25px;
    border-radius: 18px;
    text-align: center;
    margin-bottom: 20px;
">
    <h2 style="color:#5b21b6; margin-bottom:8px;">
        Welcome to Your PDF Assistant! 👋
    </h2>
    <p style="color:#334155; font-size:16px;">
        Upload your document and let AI help you understand it.
        Ask questions and get answers directly from your PDF.
    </p>
</div>
""", unsafe_allow_html=True)


st.write(
    "Upload your PDF, process it, and ask questions about its content."
)

uploaded_file = st.file_uploader(
    "📄 Upload your PDF file",
    type=["pdf"]
)


# ==================================
# PROCESS PDF
# ==================================

if uploaded_file is None:

    st.info("Please upload a PDF file to get started.")

else:

    pdf_bytes = uploaded_file.getvalue()
    file_hash = hashlib.sha256(pdf_bytes).hexdigest()

    st.sidebar.subheader("📄 Uploaded Document")
    st.sidebar.write(uploaded_file.name)


    st.sidebar.markdown("### 📊 Document Information")

    st.sidebar.info(f"📄 File: {uploaded_file.name}")

    st.sidebar.markdown("### 🤖 AI Technologies")

    st.sidebar.caption("✨ AI Model: Gemini")
    st.sidebar.caption("🗄️ Vector Database: Pinecone")
    st.sidebar.caption("🔍 Search: Semantic Search")

    
 
    if st.session_state.processed_file_hash != file_hash:

        st.info("Your PDF is ready to be processed.")

        if st.button("⚙️ Process PDF", type="primary"):

            try:
                with st.spinner("Processing your PDF..."):

                    # Extract PDF text
                    pdf_reader = PdfReader(BytesIO(pdf_bytes))
                    full_text = ""

                    for page in pdf_reader.pages:
                        page_text = page.extract_text()

                        if page_text:
                            full_text += page_text + "\n"

                    if not full_text.strip():
                        st.error("No readable text found in this PDF.")
                        st.stop()

                    # Divide text into chunks
                    chunk_size = 500
                    overlap = 50

                    chunks = []
                    start = 0

                    while start < len(full_text):
                        end = start + chunk_size
                        chunks.append(full_text[start:end])
                        start += chunk_size - overlap

                    # Generate embeddings
                    all_embeddings = []

                    for chunk in chunks:
                        response = client.models.embed_content(
                            model="gemini-embedding-001",
                            contents=chunk
                        )

                        embedding = response.embeddings[0].values
                        all_embeddings.append(embedding)

                    # Create unique namespace
                    namespace = "pdf-" + file_hash[:16]

                    # Prepare Pinecone records
                    records = []

                    for i, (chunk, embedding) in enumerate(
                        zip(chunks, all_embeddings)
                    ):
                        records.append({
                            "id": f"chunk-{i}",
                            "values": embedding,
                            "metadata": {
                                "text": chunk,
                                "chunk_number": i + 1
                            }
                        })

                    # Upload to Pinecone
                    index.upsert(
                        vectors=records,
                        namespace=namespace
                    )

                    # Save processing information
                    st.session_state.processed_file_hash = file_hash
                    st.session_state.processed_namespace = namespace
                    st.session_state.messages = []

                st.success("PDF processed successfully!")
                st.success(f"{len(records)} chunks uploaded to Pinecone!")

                st.rerun()

            except Exception as e:
                st.error(f"PDF processing error: {e}")

    else:

        st.sidebar.success("✅ PDF Processed")

        st.success("Your PDF is ready for questions!")

        st.divider()

        # ==================================
        # DISPLAY CHAT HISTORY
        # ==================================

        for message in st.session_state.messages:

            with st.chat_message(message["role"]):
                st.markdown(message["content"])

        # ==================================
        # CHAT INPUT
        # ==================================

        question = st.chat_input(
            "Ask anything about your PDF..."
        )

        if question:

            # Display user question
            st.session_state.messages.append({
                "role": "user",
                "content": question
            })

            with st.chat_message("user"):
                st.markdown(question)

            # Generate answer
            with st.chat_message("assistant"):

                with st.spinner("Searching your PDF..."):

                    try:
                        # Generate question embedding
                        response = client.models.embed_content(
                            model="gemini-embedding-001",
                            contents=question
                        )

                        query_embedding = response.embeddings[0].values

                        # Search Pinecone
                        results = index.query(
                            vector=query_embedding,
                            top_k=3,
                            include_metadata=True,
                            namespace=st.session_state.processed_namespace
                        )

                        # Collect PDF context
                        context = "\n\n".join(
                            match.metadata.get("text", "")
                            for match in results.matches
                            if match.metadata
                        )

                        if not context.strip():

                            answer_text = (
                                "I could not find relevant information "
                                "in your uploaded PDF."
                            )

                        else:

                            # Generate answer using Gemini
                            prompt = f"""
Answer the question using only the following PDF context.

PDF Context:
{context}

Question:
{question}

If the answer is not in the PDF, say:
The answer is not available in the uploaded PDF.
"""

                            answer = client.models.generate_content(
                                model="gemini-3.5-flash-lite",
                                contents=prompt
                            )

                            answer_text = answer.text or (
                                "Sorry, I could not generate an answer."
                            )

                    except Exception as e:

                        answer_text = f"Something went wrong: {e}"

                st.markdown(answer_text)

            # Save assistant answer
            st.session_state.messages.append({
                "role": "assistant",
                "content": answer_text
            })
