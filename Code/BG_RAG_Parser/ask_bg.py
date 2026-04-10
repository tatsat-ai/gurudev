import chromadb
from chromadb.utils import embedding_functions
import requests
import json

client = chromadb.PersistentClient(path="C:/bhaktivedanta/chromadb")

ef = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
)

collection = client.get_collection(
    name="bhagavad_gita",
    embedding_function=ef
)

def query_chromadb(question, n_results=3):
    results = collection.query(
        query_texts=[question],
        n_results=n_results
    )
    contexts = []
    for metadata in results["metadatas"][0]:
        contexts.append(
            f"Chapter {metadata['chapter']}, Verse {metadata['verse']}:\n"
            f"Translation: {metadata['translation']}\n"
            f"Purport: {metadata['purport']}"
        )
    return "\n\n---\n\n".join(contexts)

def ask_qwen(question):
    context = query_chromadb(question)
    
    prompt = f"""You are a Vaishnava scholar with deep knowledge of Bhagavad-gita As It Is 
by His Divine Grace A.C. Bhaktivedanta Swami Prabhupada. Answer the question using 
the provided verses and purports. Always cite the chapter and verse number.

Relevant verses:
{context}

Question: {question}"""

    response = requests.post(
        "http://localhost:11434/api/generate",
        json={
            "model": "qwen3:14b",
            "prompt": prompt,
            "stream": False
        }
    )
    return response.json()["response"]

# Interactive loop
print("Bhagavad-gita Q&A (type 'quit' to exit)\n")
while True:
    question = input("Your question: ")
    if question.lower() == "quit":
        break
    print(f"\nAnswer: {ask_qwen(question)}\n")
