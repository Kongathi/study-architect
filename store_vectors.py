import chromadb
from chromadb.utils import embedding_functions
from ingest import extract_smart_text, chunk_text

# 1. Initialize ChromaDB (Local mode)
# This creates a folder called 'study_db' to keep your data permanent
client = chromadb.PersistentClient(path="./study_db")

# 2. Setup the Embedding Function 
# 'all-MiniLM-L6-v2' is fast, lightweight, and perfect for a student project
default_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")

# 3. Create or Get a Collection
collection = client.get_or_create_collection(name="syllabus_repo", embedding_function=default_ef)

def store_in_db(chunks):
    print(f"--- Vectorizing {len(chunks)} chunks... This might take a minute ---")
    
    # We need unique IDs for every chunk
    ids = [f"chunk_{i}" for i in range(len(chunks))]
    
    # Store everything!
    collection.add(
        documents=chunks,
        ids=ids
    )
    print("✅ Successfully stored chunks in ChromaDB!")

if __name__ == "__main__":
    # Import the chunks from our previous step
    raw_text = extract_smart_text("syllabus.pdf")
    chunks = chunk_text(raw_text)
    
    if chunks:
        store_in_db(chunks)
        
        # Test Query: Let's see if it can find something!
        results = collection.query(
            query_texts=["What are the main topics?"],
            n_results=2
        )
        print("\n--- Test Retrieval Result ---")
        print(results['documents'][0][0][:300] + "...")