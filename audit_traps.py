import json
import gzip
import csv

# 1. Load the full candidate database into memory for fast lookup
print("Loading candidates database...")
candidates_db = {}
opener = gzip.open('candidates.jsonl.gz', 'rt', encoding='utf-8') if __import__('os').path.exists('candidates.jsonl.gz') else open('candidates.jsonl', 'r', encoding='utf-8')
with opener as f:
    for line in f:
        if line.strip():
            c = json.loads(line)
            candidates_db[c['candidate_id']] = c
print(f"Loaded {len(candidates_db)} candidates.")

# 2. Load your submission
print("Checking your submission.csv...")
top_100_ids = []
with open('submission.csv', 'r', encoding='utf-8') as f:
    reader = csv.DictReader(f)
    for row in reader:
        top_100_ids.append(row['candidate_id'])

# 3. Trap Detection Logic
honeypots = 0
keyword_stuffers = 0
consulting_only = 0
consulting_firms = {'tcs', 'infosys', 'wipro', 'accenture', 'cognizant', 'capgemini', 'hcl', 'tech mahindra', 'mindtree'}
wrong_titles = {'marketing', 'hr', 'accountant', 'frontend', 'project manager', 'operations', 'graphic designer', 'business analyst', 'qa engineer'}
core_ai_skills = {'faiss', 'pinecone', 'weaviate', 'qdrant', 'milvus', 'embeddings', 'xgboost', 'lightgbm', 'information retrieval'}

print("\n--- TRAP AUDIT REPORT ---")
for rank, cid in enumerate(top_100_ids, 1):
    if cid not in candidates_db:
        print(f"⚠️ Rank {rank}: {cid} NOT FOUND in database!")
        continue
        
    c = candidates_db[cid]
    title = c['profile']['current_title'].lower()
    skills_list = c.get('skills', [])
    
    # Check 1: Keyword Stuffer
    has_wrong_title = any(wt in title for wt in wrong_titles)
    has_core_ai = any(s['name'].lower() in core_ai_skills for s in skills_list)
    if has_wrong_title and has_core_ai:
        keyword_stuffers += 1
        print(f" Rank {rank} ({cid}): KEYWORD STUFFER! Title: {c['profile']['current_title']} but has AI skills.")

    # Check 2: Consulting Only
    is_consulting = True
    for job in c.get('career_history', []):
        company = job.get('company', '').lower()
        industry = job.get('industry', '').lower()
        if not any(cf in company for cf in consulting_firms) and 'it services' not in industry:
            is_consulting = False
            break
    if is_consulting and len(c.get('career_history', [])) >= 2:
        consulting_only += 1
        print(f"⚠️ Rank {rank} ({cid}): CONSULTING TRAP! Only IT services experience.")

    # Check 3: Honeypot (Impossible Skills)
    expert_count = sum(1 for s in skills_list if s.get('proficiency') == 'expert' and s.get('duration_months', 0) < 12)
    if expert_count >= 2:
        honeypots += 1
        print(f"💀 Rank {rank} ({cid}): HONEYPOT! Has {expert_count} 'expert' skills with <12 months duration.")

# 4. Final Verdict
print("\n--- FINAL VERDICT ---")
print(f"Total Keyword Stuffers in Top 100: {keyword_stuffers}")
print(f"Total Consulting Traps in Top 100: {consulting_only}")
print(f"Total Honeypots in Top 100: {honeypots}")

if honeypots > 10:
    print("❌ DANGER: Honeypot rate > 10%. You will be DISQUALIFIED.")
else:
    print("✅ SAFE: Honeypot rate is under 10%.")

if keyword_stuffers > 5:
    print("⚠️ WARNING: Too many keyword stuffers. Your NDCG score will drop because these candidates are irrelevant.")
else:
    print("✅ SAFE: Keyword stuffer count is low.")