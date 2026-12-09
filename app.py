
from pypdf import PdfReader
from google import genai
from dotenv import load_dotenv
from pinecone import Pinecone
import os

# ==================================
# STEP 1: LOAD API KEYS
# ==================================

load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")
pinecone_key = os.getenv("PINECONE_API_KEY")

if not api_key:
    raise ValueError("Gemini API Key not found!")

if not pinecone_key:
    raise ValueError("Pinecone API Key not found!")

# Initialize Gemini
client = genai.Client(api_key=api_key)

# Connect to Pinecone
pc = Pinecone(api_key=pinecone_key)
index = pc.Index("pdf-qa-index")


# ==================================
# STEP 2: READ PDF
# ==================================

reader = PdfReader("test.pdf.pdf")

full_text = ""

for page in reader.pages:
    text = page.extract_text()

    if text:
        full_text += text + "\n"


# ==================================
# STEP 3: SPLIT TEXT INTO CHUNKS
# ==================================

chunk_size = 500
overlap = 50

chunks = []
start = 0

while start < len(full_text):
    end = start + chunk_size
    chunk = full_text[start:end]

    chunks.append(chunk)

    start += chunk_size - overlap

print("Total characters:", len(full_text))
print("Total chunks:", len(chunks))

for i, chunk in enumerate(chunks):
    print(f"\n--- Chunk {i + 1} ---")
    print(chunk)


# ==================================
# STEP 4: GENERATE GEMINI EMBEDDINGS
# ==================================

all_embeddings = []

for i, chunk in enumerate(chunks):

    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=chunk
    )

    embedding = response.embeddings[0].values
    all_embeddings.append(embedding)

    print(f"Embedding generated for chunk {i + 1}")

print("\nAll embeddings generated successfully!")
print("Total embeddings:", len(all_embeddings))
print("Dimensions:", len(all_embeddings[0]))


# ==================================
# STEP 5: UPLOAD EMBEDDINGS TO PINECONE
# ==================================

records = []

for i, (chunk, embedding) in enumerate(zip(chunks, all_embeddings)):
    records.append({
        "id": f"chunk-{i}",
        "values": embedding,
        "metadata": {
            "text": chunk,
            "chunk_number": i + 1
        }
    })

index.upsert(vectors=records)

print("\nAll chunks uploaded successfully!")
print("Total uploaded:", len(records))


# ==================================
# STEP 6: SEMANTIC SEARCH
# ==================================

def search_pdf(question, top_k=3):

    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=question
    )

    query_embedding = response.embeddings[0].values

    results = index.query(
        vector=query_embedding,
        top_k=top_k,
        include_metadata=True
    )

    print("\nRelevant information from PDF:\n")

    for match in results["matches"]:
        print("Score:", match["score"])
        print("Text:", match["metadata"]["text"])
        print("-" * 50)


# ==================================
# STEP 7: GENERATE ANSWER USING GEMINI
# ==================================

def ask_question(question):

    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=question
    )

    query_embedding = response.embeddings[0].values

    results = index.query(
        vector=query_embedding,
        top_k=3,
        include_metadata=True
    )

    context = "\n\n".join(
        match["metadata"]["text"]
        for match in results["matches"]
    )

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

    return answer.text


# ==================================
# STEP 8: INTERACTIVE CHATBOT
# ==================================

print("\n" + "=" * 50)
print("📚 PDF Q&A CHATBOT IS READY!")
print("=" * 50)

print("\nYou can now ask questions about your PDF.")
print("Type 'exit' or 'quit' to stop the chatbot.")

while True:

    question = input("\nAsk your question: ").strip()

    if question.lower() in ["exit", "quit"]:
        print("\nThank you for using PDF Q&A Bot!")
        print("Goodbye! 👋")
        break

    if not question:
        print("Please enter a question.")
        continue

    print("\nSearching your PDF...")

    try:
        answer = ask_question(question)

        print("\nAnswer:")
        print(answer)

    except Exception as e:
        print("\nSomething went wrong:", e)
