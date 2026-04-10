import json
import chromadb
from chromadb.utils import embedding_functions

# Load your JSON
with open("bhagavad-gita.json", "r", encoding="utf-8") as f:
    data = json.load(f)

# Set up ChromaDB with persistent storage
client = chromadb.PersistentClient(path="C:/bhaktivedanta/chromadb")

# Use the same embedding model as Open WebUI
ef = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
)

# Create collection
collection = client.get_or_create_collection(
    name="bhagavad_gita",
    embedding_function=ef
)

# Ingest verses
for chapter in data["chapters"]:
    for verse in chapter["verses"]:
        doc_id = f"BG_{chapter['chapter']}_{verse['verse']}"
        document = f"{verse.get('translation', '')} {verse.get('purport', '')}"
        
        collection.add(
            ids=[doc_id],
            documents=[document],
            metadatas=[{
                "source": "Bhagavad-gita As It Is",
                "chapter": chapter["chapter"],
                "verse": verse["verse"],
                "iast": verse.get("iast", ""),
                "translation": verse.get("translation", ""),
                "purport": verse.get("purport", "")
            }]
        )
        print(f"Ingested {doc_id}")

print("Done!")
