import json
import gzip
import csv
import numpy as np
from filters import is_honeypot, is_keyword_stuffer, is_consulting_only
from signals import calculate_behavioral_multiplier

# ============================================================================
# FINAL POLISH: TITLE, COMPANY, AND EXPERIENCE MULTIPLIERS
# ============================================================================

PRODUCT_COMPANIES = {
    'google', 'meta', 'apple', 'amazon', 'microsoft', 'netflix', 'uber', 
    'swiggy', 'zomato', 'flipkart', 'razorpay', 'paytm', 'phonepe', 'cred',
    'ola', 'byju', 'upgrad', 'sarvam', 'rephrase', 'haptik', 'krutrim',
    'wysa', 'meesho', 'dream11', 'policybazaar', 'pharmeasy', 'nykaa'
}

SERVICE_COMPANIES = {
    'tcs', 'infosys', 'wipro', 'accenture', 'cognizant', 'capgemini', 
    'hcl', 'tech mahindra', 'mindtree', 'ltimindtree', 'genpact'
}

def get_title_multiplier(title):
    """Rank specific AI/Search titles higher than generic software titles"""
    title_lower = title.lower()
    if any(kw in title_lower for kw in ['search engineer', 'recommendation', 'retrieval', 'ranking']):
        return 1.15  # Exact match for JD
    elif any(kw in title_lower for kw in ['nlp engineer', 'machine learning engineer', 'ml engineer']):
        return 1.10
    elif any(kw in title_lower for kw in ['ai engineer', 'applied scientist', 'data scientist']):
        return 1.00
    elif any(kw in title_lower for kw in ['software engineer', 'backend engineer', 'full stack']):
        return 0.75  # Too generic
    elif any(kw in title_lower for kw in ['specialist', 'analyst']):
        return 0.70  # Often non-technical in service companies
    return 0.80

def get_company_multiplier(company):
    """Penalize candidates currently at service companies"""
    company_lower = company.lower()
    if any(pc in company_lower for pc in PRODUCT_COMPANIES):
        return 1.10
    elif any(sc in company_lower for sc in SERVICE_COMPANIES):
        return 0.60  # Heavy penalty as per JD
    return 0.90

def get_experience_multiplier(years):
    """Reward the 5-9 year sweet spot, penalize 15+ years"""
    if 5 <= years <= 9:
        return 1.10
    elif 9 < years <= 12:
        return 0.95
    elif years > 12:
        return 0.70  # Too senior/expensive for a founding team role
    else:
        return 0.80  # Too junior

# ============================================================================
# MAIN RANKING LOGIC
# ============================================================================

def load_candidates(filepath):
    candidates = []
    opener = gzip.open(filepath, 'rt', encoding='utf-8') if filepath.endswith('.gz') else open(filepath, 'r', encoding='utf-8')
    with opener as f:
        for line in f:
            if line.strip(): candidates.append(json.loads(line))
    return candidates

def generate_reasoning(c, semantic_score, multiplier):
    title = c['profile']['current_title']
    years = c['profile']['years_of_experience']
    company = c['profile']['current_company']
    response_rate = c['redrob_signals']['recruiter_response_rate']
    
    skills = [s['name'] for s in c.get('skills', []) if s.get('proficiency') in ['advanced', 'expert']]
    top_skills = ", ".join(skills[:3]) if skills else "General ML"
    
    reasoning = f"{title} with {years} yrs at {company}. Semantic match for retrieval/ranking systems. "
    reasoning += f"Key skills: {top_skills}. "
    
    if multiplier < 0.8:
        reasoning += f"⚠️ Down-weighted due to low response rate ({response_rate}) or service company background."
    elif multiplier > 1.0:
        reasoning += f"✅ High availability (response rate {response_rate}), strong product company fit."
        
    return reasoning

def main():
    print("⚡ Phase 2: Fast Semantic Ranking & Signal Fusion (Final Polish)...")
    
    jd_embedding = np.load('jd_embedding.npy')
    candidate_embeddings = np.load('candidate_embeddings.npy')
    candidates = load_candidates('candidates.jsonl') # Change to .jsonl.gz if needed
    print(f"Loaded {len(candidates)} candidates and embeddings.")
    
    jd_norm = jd_embedding / np.linalg.norm(jd_embedding)
    cand_norms = candidate_embeddings / np.linalg.norm(candidate_embeddings, axis=1, keepdims=True)
    semantic_scores = np.dot(cand_norms, jd_norm)
    
    final_scores = []
    
    for i, c in enumerate(candidates):
        if is_honeypot(c): 
            final_scores.append((c, 0.0, 0.0))
            continue
        if is_keyword_stuffer(c): 
            final_scores.append((c, semantic_scores[i] * 0.2, semantic_scores[i]))
            continue
        if is_consulting_only(c): 
            final_scores.append((c, semantic_scores[i] * 0.5, semantic_scores[i]))
            continue
            
        # 1. Behavioral Signals
        behav_mult = calculate_behavioral_multiplier(c)
        
        # 2. Title Relevance (Search/RecSys > ML > SWE)
        title_mult = get_title_multiplier(c['profile']['current_title'])
        
        # 3. Company Tier (Product > Service)
        company_mult = get_company_multiplier(c['profile']['current_company'])
        
        # 4. Experience Sweet Spot (5-9 years)
        exp_mult = get_experience_multiplier(c['profile']['years_of_experience'])
        
        # Combine all multipliers
        total_multiplier = behav_mult * title_mult * company_mult * exp_mult
        final_score = semantic_scores[i] * total_multiplier
        
        final_scores.append((c, final_score, semantic_scores[i]))
        
    final_scores.sort(key=lambda x: x[1], reverse=True)
    top_100 = final_scores[:100]
    
    print("Writing submission.csv...")
    with open('submission.csv', 'w', newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow(['candidate_id', 'rank', 'score', 'reasoning'])
        
        for rank, (c, score, sem_score) in enumerate(top_100, 1):
            reasoning = generate_reasoning(c, sem_score, calculate_behavioral_multiplier(c))
            writer.writerow([c['candidate_id'], rank, f"{score:.6f}", reasoning])
            
    print("✅ Done! submission.csv generated.")
    
    # Print Top 5 to verify the polish worked
    print("\n--- TOP 5 CANDIDATES (Final Polish) ---")
    for rank, (c, score, _) in enumerate(top_100[:5], 1):
        print(f"{rank}. {c['candidate_id']} - {c['profile']['current_title']} @ {c['profile']['current_company']} ({c['profile']['years_of_experience']} yrs)")

if __name__ == '__main__':
    main()