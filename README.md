
# 📚 PDF Q&A Bot — Chat with Your PDF

An AI-powered PDF Question Answering Chatbot built using Python, Streamlit, Google Gemini AI, and Pinecone.

Upload any readable PDF document and ask questions about its content. The chatbot retrieves relevant information from your document and generates answers using Generative AI.

## 🚀 Features

- 📄 Upload PDF documents.
- ✂️ Extract text and divide it into chunks.
- 🧠 Generate embeddings using Google Gemini.
- 🗄️ Store document embeddings in Pinecone.
- 🔍 Search relevant information using semantic search.
- 🤖 Generate answers using Gemini AI.
- 💬 Chat interface with conversation history.
- 🎨 User-friendly Streamlit interface.
- 📊 Display PDF information and processing status.

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Programming language |
| Streamlit | Web application interface |
| Google Gemini AI | Embeddings and answer generation |
| Pinecone | Vector database |
| PyPDF | PDF text extraction |
| Python-dotenv | Environment variable management |

## ⚙️ How It Works

This project follows a Retrieval-Augmented Generation (RAG) workflow.

1. User uploads a PDF document.
2. The application extracts text from the PDF.
3. Extracted text is divided into smaller chunks.
4. Gemini generates embeddings for each chunk.
5. Embeddings are stored in Pinecone.
6. User asks a question.
7. Gemini generates an embedding for the question.
8. Pinecone retrieves the most relevant chunks.
9. Gemini generates an answer using the retrieved PDF context.

## 📁 Project Structure

```text
PDF-QA-BOT/
│
├── .venv/
├── app.py
├── streamlit_app.py
├── requirements.txt
├── README.md
├── .gitignore
└── test.pdf.pdf
```

## 💻 Installation Guide

### 1. Clone the repository

```bash
git clone YOUR_GITHUB_REPOSITORY_LINK
```

### 2. Open the project folder

```bash
cd PDF-QA-BOT
```

### 3. Create a virtual environment

```bash
python -m venv .venv
```

### 4. Activate the virtual environment

Windows PowerShell:

```powershell
.venv\Scripts\Activate.ps1
```

### 5. Install dependencies

```bash
pip install -r requirements.txt
```

## 🔑 API Keys Setup

Create a `.env` file in the project folder.

Add your API keys:

```env
GEMINI_API_KEY=your_gemini_api_key
PINECONE_API_KEY=your_pinecone_api_key
```

**Important:** Never upload your `.env` file or share your API keys publicly.

### Pinecone Configuration

Create a Pinecone index with these settings:

- Index Name: `pdf-qa-index`
- Dimension: `3072`
- Metric: `cosine`

## ▶️ Run the Application

Start the Streamlit application:

```bash
streamlit run streamlit_app.py
```

Open the local URL displayed in your terminal.

## 📖 How to Use

1. Open the PDF Q&A Bot.
2. Upload a PDF document.
3. Click the Process PDF button.
4. Wait until processing is complete.
5. Enter your question in the chat box.
6. Get an AI-generated answer based on your PDF.

## 🔒 Security

- API keys are stored in environment variables.
- The `.env` file should never be committed to GitHub.
- Keep your API credentials private.

## 👨‍💻 Project Information

**Project:** Generative AI Midterm Project

**Topic:** Chat with Your PDF — PDF Question Answering Bot

**Built With:** Python, Streamlit, Gemini AI, and Pinecone.

---

⭐ If you find this project useful, feel free to explore and learn from it!
