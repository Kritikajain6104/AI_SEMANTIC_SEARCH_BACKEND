# core/indexing.py
import os
import faiss
import numpy as np

INDEX_FILE = "index.faiss"
DIMENSION = 384  # This is the dimension for the "all-MiniLM-L6-v2" model

def initialize_index():
    """Creates a new FAISS index if one doesn't exist."""
    if not os.path.exists(INDEX_FILE):
        print("Creating a new FAISS index...")
        # Create a new index. IndexFlatL2 is a standard, exact search index.
        index = faiss.IndexFlatL2(DIMENSION)
        # We also need a way to map FAISS's internal IDs back to our database IDs.
        # IndexIDMap allows us to use our own IDs (like the TextChunk primary key).
        index = faiss.IndexIDMap(index)
        # Save the empty index.
        faiss.write_index(index, INDEX_FILE)
    return faiss.read_index(INDEX_FILE)

def add_to_index(vectors, chunk_ids):
    """
    Adds new vectors to the FAISS index and saves it.
    - vectors: A list of numpy vector embeddings.
    - chunk_ids: A list of corresponding primary key IDs from the TextChunk model.
    """
    index = initialize_index()
    
    # Ensure vectors are numpy arrays in the correct format (float32)
    vectors = np.array(vectors).astype('float32')
    chunk_ids = np.array(chunk_ids)

    # Add the new vectors and their corresponding IDs to the index
    index.add_with_ids(vectors, chunk_ids)
    
    # Save the updated index back to the file
    faiss.write_index(index, INDEX_FILE)
    print(f"Successfully added {len(vectors)} vectors to the index.")

def search_index(query_vector, top_k=5):
    """
    Searches the FAISS index for the most similar vectors.
    - query_vector: The vector representation of the user's query.
    - top_k: The number of results to return.
    """
    if not os.path.exists(INDEX_FILE):
        return [] # Return empty if no index exists

    index = faiss.read_index(INDEX_FILE)
    
    # Ensure the query vector is a 2D numpy array in float32 format
    query_vector = np.array([query_vector]).astype('float32')

    # Perform the search
    distances, ids = index.search(query_vector, top_k)
    
    # The 'ids' variable will contain the primary keys of the best matching TextChunk objects
    # We return the list of IDs, filtering out any -1s which indicate no result.
    return [int(id) for id in ids[0] if id != -1]