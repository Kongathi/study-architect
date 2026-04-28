import os
import json
import chromadb
from chromadb.utils import embedding_functions
import google.generativeai as genai
from datetime import datetime

# 1. Setup Gemini - Professional Standard
api_key = "AIzaSyCLsenH1xvsXEgpOPvzZsfbieRafu50698" # Replace with your key
genai.configure(api_key=api_key)
model = genai.GenerativeModel('gemini-2.5-flash')
BASE_DIR = os.path.dirname(os.path.abspath(__file__))
MEMORY_FILE = os.path.join(BASE_DIR, 'memory.json')
def load_memory():
    try:
        with open('memory.json', 'r') as f:
            return json.load(f)
    except FileNotFoundError:
        return {"weak_topics": [], "sessions_completed": 0}
def save_weak_topic(topic):
    memory = load_memory()
    if topic not in memory["weak_topics"]:
        memory["weak_topics"].append(topic)
        memory["sessions_completed"] += 1
        with open('memory.json', 'w') as f:
            json.dump(memory, f, indent=4)
        print(f" Memory Updated: Added '{topic}' to your weak areas.")
client_db = chromadb.PersistentClient(path="./study_db")
default_ef = embedding_functions.SentenceTransformerEmbeddingFunction(model_name="all-MiniLM-L6-v2")
collection = client_db.get_or_create_collection(name="syllabus_repo", embedding_function=default_ef)

def get_study_guidance(user_query, exam_date_str):
    # Countdown logic
    exam_date = datetime.strptime(exam_date_str, "%Y-%m-%d")
    days_left = (exam_date - datetime.now()).days
    
    # Retrieval - Using n_results=2 to stay within token limits
    results = collection.query(query_texts=[user_query], n_results=2)
    context = "\n".join(results['documents'][0])
    
    prompt = f"""
    You are an AI Study Architect for a student.
    EXAM COUNTDOWN: {days_left} days.
    SYLLABUS CONTEXT: {context}
    QUESTION: {user_query}
    
    INSTRUCTIONS:
    - Focus on topic weightage from the syllabus.
    - If days < 10, use CRUNCH MODE (bullet points).
    - If days > 10, use DEEP LEARNING (roadmap).
    """
    
    try:
        response = model.generate_content(prompt)
        return response.text
    except Exception as e:
        return f" API Error: {str(e)}. Try switching to 'gemini-2.0-flash' or check your API key."

if __name__ == "__main__":
    print("---  Study Architect Active ---")
    query = input("What do you want to study today? ")
    date = "2026-05-15"
    
    answer = get_study_guidance(query, date)
    print("\nAI RESPONSE:\n", answer)
    
    # After the answer, we ask if this was a struggle
    status = input("\nDid you find this topic difficult? (yes/no): ")
    if status.lower() == 'yes':
        save_weak_topic(query)