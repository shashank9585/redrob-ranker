import json
import gzip
import numpy as np
from sentence_transformers import SentenceTransformer

def load_candidates(filepath):
    candidates = []
    # Handle both .jsonl and .jsonl.gz
    opener = gzip.open(filepath, 'rt', encoding='utf-8') if filepath.endswith('.gz') else open(filepath, 'r', encoding='utf-8')
    with opener as f:
        for line in f:
            if line.strip():
                candidates.append(json.loads(line))
    return candidates

def get_candidate_text(c):
    """Extract the most semantically rich text from the candidate"""
    summary = c.get('profile', {}).get('summary', '')
    headline = c.get('profile', {}).get('headline', '')
    
    # Combine career descriptions for deeper context
    career_text = " ".join([job.get('description', '') for job in c.get('career_history', [])])
    
    # Combine skills
    skills_text = ", ".join([s.get('name', '') for s in c.get('skills', [])])
    
    return f"{headline}. {summary} {career_text} Skills: {skills_text}"

def main():
    print(" Phase 1: Precomputing Local Semantic Embeddings...")
    
    # Load the lightweight local AI model (runs on CPU, very fast)
    print("Downloading/Loading local model 'all-MiniLM-L6-v2' (approx 80MB)...")
    model = SentenceTransformer('all-MiniLM-L6-v2')
    
    from config import JD_TEXT
    jd_embedding = model.encode(JD_TEXT)
    np.save('jd_embedding.npy', jd_embedding)
    print("✅ Saved JD Embedding.")

    # Load candidates (Change filename if yours is not gzipped)
    candidates = load_candidates('candidates.jsonl') 
    print(f"Loaded {len(candidates)} candidates. Encoding text...")
    
    texts = [get_candidate_text(c) for c in candidates]
    
    # Encode in batches (fast on CPU)
    candidate_embeddings = model.encode(texts, batch_size=256, show_progress_bar=True)
    
    # Save to disk
    np.save('candidate_embeddings.npy', candidate_embeddings)
    print(f"✅ Saved {len(candidate_embeddings)} candidate embeddings. Ready for Phase 2!")

if __name__ == '__main__':
    main()
