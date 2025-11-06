import os
import json
from pathlib import Path
from sentence_transformers import SentenceTransformer

embedder = SentenceTransformer('BAAI/bge-base-en-v1.5')

VECTOR_DB = []

# Function to add text chunk and its embedding to the vector database
def add_to_vector_db(chunk):
    embedding = embedder.encode(chunk)
    VECTOR_DB.append((embedding, chunk))



# Function to chunk text into overlapping pieces
def chunk_text(text, chunk_size=500, overlap=50):
    """
    Split text into overlapping chunks by words.
    
    Args:
        text: The full text to chunk
        chunk_size: Number of words per chunk
        overlap: Number of words to overlap between chunks
    
    Returns:
        List of text chunks
    """
    words = text.split()
    chunks = []
    
    for i in range(0, len(words), chunk_size - overlap):
        chunk = ' '.join(words[i:i + chunk_size])
        chunks.append(chunk)
        
        # Stop if we've reached the end
        if i + chunk_size >= len(words):
            break
    
    return chunks


def load_and_chunk_transcripts(transcript_dir, chunk_size=500, overlap=50):
    """
    Load all transcripts and chunk them into smaller pieces.
    
    Args:
        transcript_dir: Directory containing transcript JSON files
        chunk_size: Number of words per chunk
        overlap: Number of words to overlap between chunks
    
    Returns:
        List of dicts with chunk text and metadata
    """
    all_chunks = []
    
    for filepath in Path(transcript_dir).rglob('transcript.json'):
        with open(filepath, 'r', encoding='utf-8') as f:
            data = json.load(f)
            
            # Get the full text
            full_text = data.get('text', '')
            if not full_text:
                continue
            
            # Chunk the text
            chunks = chunk_text(full_text, chunk_size, overlap)
            
            # Store each chunk with metadata
            for i, chunk in enumerate(chunks):
                all_chunks.append({
                    'text': chunk,
                    'hearing_id': data.get('hearing_id'),
                    'date': data.get('date'),
                    'chunk_index': i,
                    'source_file': str(filepath)
                })
    
    return all_chunks


# Load and process transcripts
transcript_dir = 'data/transcripts/2025'
print(f"Loading transcripts from {transcript_dir}...")

chunks = load_and_chunk_transcripts(transcript_dir, chunk_size=500, overlap=50)
print(f"Created {len(chunks)} chunks from transcripts")

# Add chunks to vector database
print("Creating embeddings...")
for i, chunk_data in enumerate(chunks):
    add_to_vector_db(chunk_data['text'])
    if (i + 1) % 100 == 0:
        print(f"  Processed {i + 1}/{len(chunks)} chunks...")

print(f"✓ Vector DB contains {len(VECTOR_DB)} embeddings")