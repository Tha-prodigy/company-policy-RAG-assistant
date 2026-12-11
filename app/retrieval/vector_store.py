
import chromadb

# Create a persistent ChromaDB client
client = chromadb.PersistentClient(path="./chroma_db")

# Create or get collection
collection = client.get_or_create_collection(
    name="company_policies",
    metadata={"hnsw:space": "cosine"}
)



def store_chunks(chunks: list[dict], embeddings):
    ids = []
    documents = []
    metadatas = []

    for index, chunk in enumerate(chunks):
        ids.append(f"{chunk['source']}_{index}")
        documents.append(chunk["text"])

        metadatas.append({
            "source": chunk["source"],
            "pages": ",".join(map(str, chunk["pages"]))
        })

    collection.upsert(
        ids=ids,
        documents=documents,
        embeddings=embeddings.tolist(),
        metadatas=metadatas
    )
    
    
def get_collection_count():
    return collection.count()



def retrieve_chunks(question_embedding, top_k: int = 6):
    results = collection.query(
        query_embeddings=[question_embedding.tolist()],
        n_results=top_k
    )

    return results

