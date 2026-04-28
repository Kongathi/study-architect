import pdfplumber
import chromadb
from langchain_text_splitters import RecursiveCharacterTextSplitter
from chromadb.utils import embedding_functions

# Initialize ChromaDB Client (Persistent)
client_db = chromadb.PersistentClient(path="./study_db")
default_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")

def process_pdf_dynamically(file_object, collection_name):
    """
    Takes an uploaded file object from the web UI and saves it to ChromaDB.
    """
    print(f"--- 🛠️ Ingesting: {collection_name} ---")
    
    # 1. Extraction from File Stream
    raw_text = ""
    with pdfplumber.open(file_object) as pdf:
        for page in pdf.pages:
            text = page.extract_text()
            if text:
                raw_text += text + "\n"
    
    # 2. Chunking
    text_splitter = RecursiveCharacterTextSplitter(
        chunk_size=1000,
        chunk_overlap=150,
        separators=["\n\n", "\n", " ", ""]
    )
    chunks = text_splitter.split_text(raw_text)
    
    # 3. Vector Storage
    # We sanitize the name to ensure ChromaDB accepts it
    safe_name = collection_name.replace(" ", "_").lower()[:60]
    collection = client_db.get_or_create_collection(name=safe_name, embedding_function=default_ef)
    
    # Adding chunks to the database
    collection.add(
        documents=chunks,
        ids=[f"id_{i}" for i in range(len(chunks))]
    )
    
    return len(chunks)

# Keep this for local testing if you ever want to run it via terminal
if __name__ == "__main__":
    test_path = "syllabus.pdf"
    try:
        with open(test_path, "rb") as f:
            count = process_pdf_dynamically(f, "Testing_Manual_Upload")
            print(f"✅ Successfully stored {count} chunks in ChromaDB!")
    except FileNotFoundError:
        print("Run this only if syllabus.pdf exists in the folder.")