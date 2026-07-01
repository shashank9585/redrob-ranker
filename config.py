# config.py

# The core requirements extracted from the JD
JD_TEXT = """
Senior AI Engineer at Redrob AI. We need a 'shipper' who understands retrieval, ranking, and embeddings 
before LLMs became fashionable. Must have production experience with vector databases (Pinecone, Weaviate, Qdrant, Milvus), 
hybrid search, and evaluation frameworks (NDCG, MRR). We want someone who has deployed systems to real users, 
not just a researcher or someone who only used LangChain recently. Pre-LLM era experience (BM25, Lucene, XGBoost, learning-to-rank) is highly valued.
Must have strong Python skills and experience at product companies, not just IT services/consulting firms.
Location: Pune/Noida preferred. Notice period: sub-30 days preferred.
"""

# Trap Detection Lists
CONSULTING_FIRMS = {'tcs', 'infosys', 'wipro', 'accenture', 'cognizant', 'capgemini', 'hcl', 'tech mahindra', 'mindtree', 'ltimindtree'}

# Added 'junior' to filter out junior candidates for this Senior Founding Team role
WRONG_TITLES = {
    'marketing', 'hr', 'sales', 'operations', 'accountant', 'graphic designer',
    'content writer', 'civil engineer', 'mechanical engineer', 'customer support',
    'business analyst', 'project manager', 'qa engineer', 'frontend engineer', 'junior'
}

# Core AI/IR skills that prove they aren't just keyword stuffers
CORE_ML_IR_SKILLS = {
    'xgboost', 'lightgbm', 'scikit-learn', 'bm25', 'lucene', 'information retrieval', 
    'ndcg', 'mrr', 'map', 'learning-to-rank', 'faiss', 'elasticsearch', 'opensearch'
}