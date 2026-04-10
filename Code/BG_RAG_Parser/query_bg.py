import chromadb
from chromadb.utils import embedding_functions

client = chromadb.PersistentClient(path="C:/bhaktivedanta/chromadb")

ef = embedding_functions.SentenceTransformerEmbeddingFunction(
    model_name="sentence-transformers/paraphrase-multilingual-mpnet-base-v2"
)

collection = client.get_collection(
    name="bhagavad_gita",
    embedding_function=ef
)

# Test query
results = collection.query(
    query_texts=["whatever a great man does ordinary people follow his example"],
    n_results=3
)

for i, (doc_id, metadata) in enumerate(zip(results["ids"][0], results["metadatas"][0])):
    print(f"\nResult {i+1}: {doc_id}")
    print(f"Chapter {metadata['chapter']}, Verse {metadata['verse']}")
    print(f"Translation: {metadata['translation'][:200]}")
