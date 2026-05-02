# Debales AI Agent — LangGraph + RAG + SERP

This is a submission-ready AI Intern Assignment project.

The chatbot works as a **Debales AI assistant**. It uses:

- **LangGraph** for workflow routing
- **LangChain Community** for vector database integration
- **ChromaDB** for local vector storage
- **Sentence Transformers** for embeddings
- **BeautifulSoup** for website scraping
- **SERP API** for external web queries
- **Groq LLM** for routing and final response generation



## Project Structure

debales-ai-agent/
│
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── graph.py
│   ├── scraper.py
│   ├── rag.py
│   ├── serp_tool.py
│   ├── llm.py
│   ├── config.py
│   └── prompts.py
│
├── data/
│   ├── debales_pages.json
│   └── chroma_db/
│
├── setup_project.py
├── .env.example
├── .gitignore
├── requirements.txt
└── README.md
```

## Workflow

```text
User Question
     ↓
LangGraph Router
     ↓
Route:
- debales → RAG
- external → SERP API
- mixed → RAG + SERP API
     ↓
Hard fallback checks
     ↓
Final LLM Answer
```

## Setup

### 1. Create virtual environment

```bash
python -m venv venv
```

### 2. Activate virtual environment

Windows:

```bash
venv\Scripts\activate
```

Mac/Linux:

```bash
source venv/bin/activate
```

### 3. Install dependencies

```bash
pip install -r requirements.txt
```

### 4. Create `.env`

Copy `.env

```env
GROQ_API_KEY=your_groq_api_key_here
SERPAPI_API_KEY=your_serpapi_api_key_here
GROQ_MODEL=llama-3.1-8b-instant
```

## Run

### Option 1: Run setup script

```bash
python setup_project.py
python -m app.main
```

### Option 2: Run manually

```bash
python -m app.scraper
python -m app.rag
python -m app.main
```

## Example Prompts

### Debales query

```text
What does Debales AI do?
```

Expected route:

```text
debales
```

### External query

```text
What is LangGraph?
```

Expected route:

```text
external
```

### Mixed query

```text
Compare Debales AI with LangChain.
```

Expected route:

```text
mixed
```

### Unknown Debales query

```text
What is Debales AI's exact revenue?
```

Expected behavior:

```text
I don't have enough information from the scraped Debales AI knowledge base to answer that accurately.
```

## Anti-Hallucination Strategy

This project uses two levels of fallback:

### 1. Prompt-level fallback

The final answer prompt explicitly tells the LLM not to invent facts.

### 2. Code-level hard fallback

If RAG retrieval does not return context above the similarity threshold, the system does not allow the LLM to guess.

This improves reliability and directly supports the assignment requirement: **Unknown queries → No hallucination**.

## File-by-File Explanation

### `config.py`

Stores API keys, model name, scrape URLs, data paths, and the RAG distance threshold.

### `scraper.py`

Scrapes Debales AI seed URLs, discovers relevant internal links, cleans HTML, removes scripts/navigation/footer, and saves clean text into `data/debales_pages.json`.

### `rag.py`

Loads scraped website content, chunks it, converts it into embeddings using Sentence Transformers, stores it in ChromaDB, and retrieves relevant chunks with a quality threshold.

### `serp_tool.py`

Calls SERP API for external questions and returns clean search results with title, snippet, and URL.

### `llm.py`

Uses Groq LLM for route classification and final response generation.

### `prompts.py`

Stores routing and final response prompts separately for clean prompt management.

### `graph.py`

Defines the LangGraph workflow using nodes and conditional edges:

- Router node
- RAG node
- SERP node
- Final answer node

It also contains hard fallback logic.

### `main.py`

Runs the CLI chatbot.

## Demo Video 
https://drive.google.com/file/d/1hK2s-N3hsAI8p-5ZDhV7ewa1nT6PmrG9/view?usp=sharing
