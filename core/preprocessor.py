# core/preprocessor.py
import spacy
import re

# Load the spaCy model once when the module is loaded
try:
    nlp = spacy.load("en_core_web_sm")
except OSError:
    print("Downloading 'en_core_web_sm' model...")
    spacy.cli.download("en_core_web_sm")
    nlp = spacy.load("en_core_web_sm")

def clean_and_chunk_text(text, chunk_size=300, overlap=50):
    """
    Cleans the input text and splits it into overlapping chunks.
    """
    # A simple cleaning step to remove extra whitespace
    text = re.sub(r'\s+', ' ', text).strip()

    doc = nlp(text)
    tokens = [token.text for token in doc]

    if not tokens:
        return []

    chunks = []
    for i in range(0, len(tokens), chunk_size - overlap):
        chunk_tokens = tokens[i:i + chunk_size]
        chunks.append(" ".join(chunk_tokens))

    return chunks