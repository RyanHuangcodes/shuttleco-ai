# RAG. layer 2 which is Searching a companies document chunks
# getting the vector values in Chroma

from functools import lru_cache

import chromadb

CHROMA_PATH = "chroma_store"  # folder on disk where chroma saves everything


@lru_cache  # Creates database conection once and reuses it
def get_client():
    return chromadb.PersistentClient(path=CHROMA_PATH)


def retrieve(question, collection_name, k=4):
    """Return the k chunks whose meaning is closest to the question."""
    collection = get_client().get_collection(
        collection_name
    )  # get database connection, get collection opens tables of chunks once ingest.py is filled
    results = collection.query(
        query_texts=[question], n_results=k
    )  # turns questions into embedding and compares to the chunk embeddings, gives back k closest ones

    chunks = []
    for text, meta, distance in zip(
        results["documents"][0], results["metadatas"][0], results["distances"][0]
    ):
        chunks.append(
            {
                "text": text,  # the actual words of the section
                "source": meta["source"],  # which file ( "return_policy.md")
                "section": meta[
                    "section"
                ],  # which heading: "Rules by product type > Shuttles"
                "distance": distance,  # how close in meaning: lower = closer
            }
        )

    return chunks


# Now turn the chunk into text for the prompt


def format_context(chunks):
    """Wrap each chunk in <source> tags so Claude knows where it came from."""
    parts = []
    for c in chunks:
        parts.append(
            f'<source file="{c["source"]}" section="{c["section"]}">\n{c["text"]}\n</source>'
        )
    return "\n\n".join(parts)
