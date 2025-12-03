# Steam Game Semantic Search (RAG Retrieval System)

A Retrieval-Augmented Generation (RAG) pipeline designed to find video games based on natural language queries. This project implements the **retrieval** component of RAG, ingesting game data, generating embeddings, and performing semantic search without LLM generation.

## Overview

This system allows users to search for games using abstract descriptions (e.g., "Atmospheric survival game with zombies" or "Relaxing strategy with building") rather than strict keyword matching. It utilizes OpenAI embeddings and ChromaDB to understand the *meaning* behind the search query.

## Architectural Decisions & Reasoning

### 1. Dataset Selection
* **Source:** Steam Games Dataset (Kaggle).
* **Why:** Video game data provides a perfect mix of unstructured text (descriptions, plot) and semi structured metadata (genres, community tags). This allows for rich semantic queries that test the system's ability to understand "vibe" and gameplay mechanics. As a gamer myself I would appreciate a chat bot like this to help my find a game that would suit my intrests. 
* **Preprocessing:** To align with the constraints of the assignment (small dataset), the ingestion script filters for the top 150 most relevant rows and replaces missing values with empty strings.

### 2. Vector Database: ChromaDB
* **Choice:** ChromaDB (Persistent Client).
* **Reasoning:**
    1.  **Local & Lightweight:** Chroma runs locally without requiring external server setup or Docker containers, making it ideal for this assignment.
    2.  **Python Integration:** Seamless integration with the Python ecosystem.

### 3. Chunking Strategy: "Logical Chunking"
* **Strategy:** 1 Game = 1 Chunk.
* **Reasoning:** Unlike long PDF documents where splitting text by character count is necessary, this dataset consists of distinct entities (Games). Splitting a game's description in half would sever the context.
* **Implementation:** I concatenated the `Game Name`, `Genres`, `Community Tags`, and `Short Description` into a single, rich context window for the embedding model.

### 4. Embedding Model & Metrics
* **Model:** `text-embedding-3-small` (OpenAI). Chosen for its high performance-to-cost ratio and low latency.
* **Metric:** Cosine Similarity. I configured ChromaDB to use `hnsw:space`: `cosine` because it is the industry standard for normalizing text vector comparisons, providing more accurate similarity scores than Euclidean distance.

### 5. Deployment Strategy (No Docker)
* **Decision:** I chose native Python virtual environments (`venv`) over Docker.
* **Reasoning:** * **Simplicity:** For a dataset of this size (<1MB) and a local file-based database (ChromaDB), containerization adds unnecessary abstraction layers.
    * **Persistence:** Docker requires volume mounting to persist the ChromaDB storage, which introduces complexity for the reviewer without adding functional value for a local demo.
    * **Development Speed:** Direct execution allows for faster iteration and debugging for this specific scope.

---

## 🛠️ Tech Stack

* **Language:** Python
* **Backend:** FastAPI (chosen for speed and auto-generated Swagger docs).
* **Vector Store:** ChromaDB.
* **Frontend:** Vanilla HTML/CSS/JS (Clean separation of concerns with a dedicated `static` folder).
* **AI:** OpenAI API (Embeddings).

---

## ⚙️ Setup Instructions

### 1. Clone & Environment
Clone the repository and navigate to the project folder:
```bash
cd steam_rag_project
```
Create and activate a virtual environment:
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# Mac/Linux
python3 -m venv venv
source venv/bin/activate
```
### 2. Install Dependencies
Clone the repository and navigate to the project folder:
```bash
pip install -r requirements.txt
```
### 3.API Key Configuration 
Create a file named `.env` in the root directory and add your OpenAI API key:

<pre>
OPENAI_API_KEY=sk-proj-your-key-here...
</pre>

## User Guide
### Step 1: Ingest Data
Run the ingestion script to process the CSV, generate embeddings, and populate the Vector Database.
```bash
python ingest.py
```
Expected Output: `Successfully ingested 150 documents into collection...`
### Step 2: Start the Server
Launch the FastAPI backend:
```bash
uvicorn main:app --reload
```
### Step 3: Access the UI
Open your browser and navigate to: https://www.google.com/search?q=http://127.0.0.1:8000

Interaction
Type a natural language query into the search bar.
* Try: "Free to play shooter"
* Try: "Difficult RPG with dark atmosphere"
* Try: "Co-op survival"

The system will display the top 5 matches with their similarity scores.

## Project Structure

```
steam_rag_project/
├── chromadb_data/      # Local storage for vector embeddings (Generated)
├── data/               # Contains the dataset (steam_games.csv)
├── static/             # Frontend assets
│   ├── index.html
│   ├── style.css
│   └── script.js
├── .env                # API Keys (Not tracked in git)
├── ingest.py           # Data processing & embedding pipeline
├── main.py             # FastAPI backend & retrieval logic
├── requirements.txt    # Project dependencies
└── README.md           # Documentation
```