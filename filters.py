from config import CONSULTING_FIRMS, WRONG_TITLES, CORE_ML_IR_SKILLS

def is_honeypot(c):
    """Detect impossible profiles (e.g., 10 expert skills with 1 year experience)"""
    skills = c.get('skills', [])
    years = c.get('profile', {}).get('years_of_experience', 0)
    expert_count = sum(1 for s in skills if s.get('proficiency') == 'expert')
    
    # Trap: Too many expert skills for low experience
    if expert_count > 4 and years < 4:
        return True
    return False

def is_keyword_stuffer(c):
    """Detect candidates with AI skills but wrong career context (e.g., Marketing Manager with 'LangChain')"""
    title = c.get('profile', {}).get('current_title', '').lower()
    
    # Trap: Wrong title
    if any(wt in title for wt in WRONG_TITLES):
        return True
        
    # Trap: Only knows LangChain/OpenAI but no core ML/IR fundamentals
    skills = [s.get('name', '').lower() for s in c.get('skills', [])]
    has_core_ml = any(s in skills for s in CORE_ML_IR_SKILLS)
    has_llm_wrapper = any(s in skills for s in ['langchain', 'openai', 'chatgpt'])
    
    if has_llm_wrapper and not has_core_ml:
        return True
    return False

def is_consulting_only(c):
    """Detect candidates who only worked at IT service companies"""
    career = c.get('career_history', [])
    if len(career) < 2:
        return False
        
    for job in career:
        company = job.get('company', '').lower()
        industry = job.get('industry', '').lower()
        # If they worked at a product company or non-IT industry, they are safe
        if not any(cf in company for cf in CONSULTING_FIRMS) and 'it services' not in industry:
            return False
    return True