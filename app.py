from pypdf import PdfReader

# PDF read karna
reader = PdfReader("test.pdf.pdf")

# Complete PDF ka text collect karna
full_text = ""

for page in reader.pages:
    text = page.extract_text()

    if text:
        full_text += text + "\n"

# Text ko chunks mein divide karna
chunk_size = 500
overlap = 50

chunks = []

start = 0

while start < len(full_text):
    end = start + chunk_size

    chunk = full_text[start:end]

    chunks.append(chunk)

    start += chunk_size - overlap

# Results display karna
print("Total characters:", len(full_text))
print("Total chunks:", len(chunks))

for i, chunk in enumerate(chunks):
    print(f"\n--- Chunk {i + 1} ---")
    print(chunk)


    # ==================================
# STEP 6: GENERATE GEMINI EMBEDDING
# ==================================

from google import genai
from dotenv import load_dotenv
import os

# Load Gemini API key
load_dotenv()

api_key = os.getenv("GEMINI_API_KEY")

if not api_key:
    raise ValueError("Gemini API Key not found!")

# Initialize Gemini client
client = genai.Client(api_key=api_key)

# Generate embedding for first chunk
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




# STEP: Upload embeddings to Pinecone

from pinecone import Pinecone
import os

# Connect to Pinecone
pc = Pinecone(api_key=os.getenv("PINECONE_API_KEY"))

# Connect to existing index
index = pc.Index("pdf-qa-index")

# Prepare records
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

# Upload records
index.upsert(vectors=records)

print("All chunks uploaded successfully!")
print("Total uploaded:", len(records))



# STEP: Semantic Search

def search_pdf(question, top_k=3):

    # Convert question into embedding
    response = client.models.embed_content(
        model="gemini-embedding-001",
        contents=question
    )

    query_embedding = response.embeddings[0].values

    # Search in Pinecone
    results = index.query(
        vector=query_embedding,
        top_k=top_k,
        include_metadata=True
    )

    # Display relevant results
    print("\nRelevant information from PDF:\n")

    for match in results["matches"]:
        print("Score:", match["score"])
        print("Text:", match["metadata"]["text"])
        print("-" * 50)


# Test search
search_pdf("What is Generative AI?")




# STEP: Generate Answer using Gemini

def ask_question(question):

    # Search relevant PDF content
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

    # Collect PDF context
    context = "\n\n".join(
        match["metadata"]["text"]
        for match in results["matches"]
    )

    # Ask Gemini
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

    print("\nQuestion:", question)
    print("\nAnswer:", answer.text)


# Test the chatbot
ask_question("What is Generative AI?")
