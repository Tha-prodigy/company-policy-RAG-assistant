# Kestrel Nova Company Policy Assistant

An AI-powered **Retrieval-Augmented Generation (RAG)** application that answers employee questions using Kestrel Nova Ltd's internal company policies.

The assistant retrieves relevant information from company policy documents, passes that information to Google's Gemini model, and generates answers with source citations. If the available documents do not contain enough information to answer a question, the assistant refuses to guess.

## Features

- Answers employee questions using company policy documents.
- Retrieves relevant document sections using semantic search.
- Generates answers using Google Gemini.
- Includes source citations in generated answers.
- Refuses questions that cannot be answered from the available policies.
- Exposes a REST API through FastAPI.

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python 3.12 |
| API framework | FastAPI |
| LLM | Gemini 3.5 Flash Lite |
| Embedding model | all-MiniLM-L6-v2 |
| Vector database | ChromaDB |
| Document processing | pypdf |
| Embedding framework | Sentence Transformers |

## How It Works

The application follows a Retrieval-Augmented Generation (RAG) architecture.

1. **Document ingestion:** Company policy documents are loaded and their text is extracted.
2. **Text splitting:** Documents are divided into smaller chunks.
3. **Embedding generation:** Each chunk is converted into a numerical vector using the embedding model.
4. **Vector storage:** The embeddings, text chunks, and source metadata are stored in ChromaDB.
5. **Retrieval:** When an employee asks a question, the question is embedded and compared against stored document embeddings.
6. **Answer generation:** The most relevant chunks are passed to Gemini, which generates an answer based only on the retrieved policy information.
7. **Source citation:** The generated answer identifies the policy document and relevant page information.

## Design Choices and Reasoning

### 1. Document Chunking

Documents are split into chunks of approximately **180 tokens**, with an overlap of **30 tokens** between consecutive chunks.

**Why?**

Embedding an entire document as one vector can make retrieving specific information less precise. Smaller chunks allow the system to retrieve information relevant to a particular question rather than relying on an entire document.

The 30-token overlap helps preserve context between consecutive chunks, reducing the risk of splitting related information across chunk boundaries.

### 2. Embedding Model: all-MiniLM-L6-v2

The project uses the `all-MiniLM-L6-v2` model from Sentence Transformers.

It converts text into numerical vectors with **384 dimensions**.

**Why?**

- It is relatively lightweight compared with larger embedding models.
- It can run locally without requiring a remote embedding API.
- It provides semantic representations that allow the system to retrieve text based on meaning rather than exact keyword matches.
- It was suitable for the project's relatively small collection of policy documents.

### 3. Retrieval: Top 6 Chunks

The retrieval system fetches the **6 most relevant chunks** from ChromaDB for each question.

**Why?**

Retrieving too few chunks can exclude important information, especially when an answer requires combining information from different sections of a policy.

Retrieving too many can introduce irrelevant information and increase the amount of context passed to the LLM.

Six chunks provided a practical balance during testing and helped resolve questions that were initially being incorrectly refused.

### 4. Similarity Threshold and Refusal Mechanism

The application uses a maximum cosine distance threshold of **0.75**.

Only retrieved chunks within this threshold are considered sufficiently relevant to provide context to the generation stage.

**How refusal works:**

- The system retrieves the most relevant policy chunks.
- Retrieved chunks are checked against the configured distance threshold.
- If no sufficiently relevant information is available, the assistant refuses to answer.
- Gemini is also instructed to use only the supplied policy context and not invent missing information.
- Answers should identify their supporting policy sources.

This approach helps reduce unsupported answers and prevents the assistant from presenting assumptions as official company policy.

The threshold was experimentally tuned against the project's test questions. It is specific to this implementation and is not a universal value for every RAG application.

## Setup and Installation

### Prerequisites

- Python 3.12 or later
- A Google Gemini API key
- Git

### 1. Clone the repository

```bash
git clone <YOUR_GITHUB_REPOSITORY_URL>
cd rag_chatbot
```

### 2. Create a virtual environment

```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Configure environment variables

Create a `.env` file in the project root:

```env
GEMINI_API_KEY=your_gemini_api_key
```

Replace the placeholder with your actual Gemini API key.

**Important:** Never commit your `.env` file or expose your API key publicly.

### 5. Ingest the policy documents

Run the document ingestion pipeline to load the policy documents, split their contents, generate embeddings, and store the resulting records in ChromaDB.

The vector database is generated locally and does not need to be committed to Git.

### 6. Start the API server

```bash
uvicorn app.main:app --reload
```

### 7. Access the API documentation

Open:

```text
http://127.0.0.1:8000/docs
```

Use the Swagger interface to test the `POST /ask` endpoint.

## Example API Request

**Endpoint:** `POST /ask`

```json
{
  "question": "How many days of annual leave do I get after my probation ends?"
}
```

The response contains the original question and the generated answer, including its supporting policy citation.

## Project Structure

```text
rag_chatbot/
├── app/
│   ├── api/
│   │   └── routes.py
│   ├── generation/
│   │   └── generator.py
│   ├── ingestion/
│   │   ├── document_loader.py
│   │   ├── text_splitter.py
│   │   ├── embedder.py
│   │   └── pipeline.py
│   ├── retrieval/
│   │   └── vector_store.py
│   └── main.py
├── data/
│   └── documents/
│       └── company policy documents
├── tests/
├── .env
├── .gitignore
├── requirements.txt
└── README.md
```

## Evaluation and Testing

The application was evaluated using 15 predefined questions covering different areas of the company's policies.

The questions included:
- Annual leave and sick leave.
- Remote and hybrid work arrangements.
- Business travel and expense reimbursement.
- IT equipment and security.
- Learning and development.
- Parental leave and gifts.
- Questions about information not covered by the available policies.

### Test Results

| Evaluation Metric | Result |
|---|---:|
| Total questions | 15 |
| Correct policy answers | 12 |
| Correct refusals | 3 |
| Failures | 0 |
| Overall success rate | 100% |

**Interpretation:**

- **12 correct answers:** The assistant successfully retrieved relevant policy information and provided answers that were manually verified against the source documents.
- **3 correct refusals:** The assistant correctly declined questions about information not available in the policy documents.
- **0 failures:** All 15 questions produced the expected outcome.

The evaluation was conducted manually through FastAPI's Swagger interface.

The 100% success rate represents the results of this specific 15-question evaluation, not a guarantee of perfect performance on unseen questions.

## Future Improvements

- Automated evaluation using a larger question dataset.
- Improved retrieval through reranking.
- Support for additional document formats.
- Better handling of complex questions requiring information from multiple policies.
- Authentication and role-based access control.
- A conversational user interface.

## Project Objective

The goal of this project was to build a practical RAG application that demonstrates how large language models can be grounded in private organisational knowledge, provide traceable answers, and avoid generating unsupported information.