import os
import pandas as pd # For data manipulation
import chromadb # Using ChromaDB as it is an open-source easy to work with vector database that runs locally
import chromadb.utils.embedding_functions as embedding_functions
from dotenv import load_dotenv

# Load environment variables
load_dotenv()
openai_api_key = os.getenv("OPENAI_API_KEY")

if not openai_api_key:
    raise ValueError("OPENAI_API_KEY not found in .env file")

'''Chose interesting data set regarding steam games. 
The dataset itself is very large but I will limit the number of ingested rows to 150 as requested'''

DATA_PATH = "data/steam_games_small.csv" # path to the CSV file
COLLECTION_NAME = "steam_games_collection"

LIMIT_ROWS = 150 # Big dataset, limiting the number of rows as requested

def ingest_data():
    print("Starting data ingestion...")

    try: 
        df = pd.read_csv(DATA_PATH, low_memory=False) # Load the CSV file, disable low_memory to avoid dtype warnings
        print(f"Oringinal CSV loaded, has {len(df)} rows.")
    except FileNotFoundError:
        print(f"Error: The file at {DATA_PATH} was not found.")
        return
    
    ''' Tried to add about_the_game but it was too long and caused UI robustness.'''

    # Using relevant columns only
    required_columns = ['name', 'genres','tags','short_description'] 
    
    # Check if required columns exist
    missing_cols = [col for col in required_columns if col not in df.columns]
    if missing_cols:
        print(f"Error: Missing required columns: {missing_cols}")
        return
    
    # Taking only the required columns and limiting rows
    df_subset = df[required_columns].head(LIMIT_ROWS).copy()
    df_subset = df_subset.fillna('')  # Fill any remaining NAs with empty strings
    print(f"Processing top {LIMIT_ROWS} rows with selected columns...")

    # Initialize ChromaDB client and embedding function
    chroma_client = chromadb.PersistentClient(path="chromadb_data")
    openai_ef = embedding_functions.OpenAIEmbeddingFunction(
        api_key=openai_api_key,
        model_name="text-embedding-3-small"
    )

    # Delete existing collection if exists
    try:
        chroma_client.delete_collection(name=COLLECTION_NAME)
        print(f"Existing collection '{COLLECTION_NAME}' deleted to start fresh.")
    except Exception:
        pass

    # Create new collection
    collection = chroma_client.create_collection(
        name=COLLECTION_NAME,
        embedding_function=openai_ef,
        metadata={"hnsw:space": "cosine"}
    )

    documents = []
    metadatas = []  
    ids = []

    for index, row in df_subset.iterrows():
        
        '''Combine relevant text fields into a single logical document, each game is one document 
            since this is a CSV file each row is one record'''
        
        combined_text = (
            f"Game Name: {row['name']}\n"
            f"Genres: {row['genres']}\n" 
            f"Description: {row['short_description']}\n"
            f"Community Tags: {row['tags']}\n"
        )
        documents.append(combined_text)
        
        # Add relevant metadata for potential filtering or search
        metadatas.append({
            "name": row['name'],
            "genres": row['genres']
        })
        ids.append(str(index))

    print("generating embeddings and storing in ChromaDB...")
    collection.add(
        documents=documents,
        metadatas=metadatas,
        ids=ids
    )

    print(f"Data ingestion completed. {len(documents)} records added to collection '{COLLECTION_NAME}'.")

if __name__ == "__main__":
    ingest_data()

