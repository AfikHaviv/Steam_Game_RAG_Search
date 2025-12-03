import os
from fastapi import FastAPI, HTTPException
import chromadb
import chromadb.utils.embedding_functions as embedding_functions
from dotenv import load_dotenv
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse

# Load environment variables
load_dotenv()
openai_api_key = os.getenv("OPENAI_API_KEY")

if not openai_api_key:
    raise ValueError("OPENAI_API_KEY not found in .env file")

app = FastAPI(title="Steam Games RAG")

# Initialize ChromaDB using presistent to read from db created during ingestion
chroma_client = chromadb.PersistentClient(path="chromadb_data")

# Initialize OpenAI embedding function
openai_ef = embedding_functions.OpenAIEmbeddingFunction(
    api_key=openai_api_key,
    model_name="text-embedding-3-small"
)

try:
    collection = chroma_client.get_collection(
        name="steam_games_collection",
        embedding_function=openai_ef
    )
except Exception as e:
    print(f"Error accessing collection: {e}")
    exit(1)

SIMILARITY_THRESHOLD = 0.4  # Define a similarity threshold


@app.get("/search")
async def search(query: str):
    print(f"Received search query: {query}") # Logging for debugging
    try:
        results = collection.query(
            query_texts=[query],
            n_results=5 # Return top 5 matching results
        )

        formatted_results = []
        if results["documents"] and len(results["documents"][0]) > 0:
            for i in range(len(results["documents"][0])):
                distance = results["distances"][0][i]
                similarity_score = 1 - distance  # Convert distance to similarity score

                if similarity_score < SIMILARITY_THRESHOLD:
                    continue  # Skip results below the similarity threshold

                item = {
                    "id" : results["ids"][0][i],
                    "text": results["documents"][0][i],
                    "score": similarity_score,
                    "metadata": results["metadatas"][0][i] if results["metadatas"]else {}
                }

                formatted_results.append(item)
        return {"results": formatted_results}
    except Exception as e:
        print(f"Error during search: {e}")
        raise HTTPException(status_code=500, detail=str(e))
    
app.mount("/static", StaticFiles(directory="static"), name="static")
@app.get("/")
async def read_root():
    return FileResponse("static/index.html")
