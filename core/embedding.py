# core/embedding.py
from sentence_transformers import SentenceTransformer

# Load the model once when the module is loaded for efficiency
try:
    model = SentenceTransformer("all-MiniLM-L6-v2")
except Exception as e:
    print(f"Error loading SentenceTransformer model: {e}")
    model = None

def generate_embeddings(chunks):
    """
    Converts a list of text chunks into a list of vector embeddings.
    """

    if model is None:
        raise Exception("SentenceTransformer model is not loaded.")

    embeddings = model.encode(chunks, show_progress_bar=True)
    return embeddings