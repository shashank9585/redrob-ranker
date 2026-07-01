def calculate_behavioral_multiplier(c):
    """Integrate Redrob Signals: Down-weight unavailable candidates"""
    signals = c.get('redrob_signals', {})
    multiplier = 1.0
    
    # 1. Response Rate (Crucial for a startup)
    response_rate = signals.get('recruiter_response_rate', 0.5)
    if response_rate < 0.2:
        multiplier *= 0.6  # Heavy penalty for ignoring recruiters
    elif response_rate < 0.5:
        multiplier *= 0.85
    elif response_rate > 0.8:
        multiplier *= 1.05 # Bonus for highly responsive
        
    # 2. Notice Period
    notice_days = signals.get('notice_period_days', 60)
    if notice_days > 90:
        multiplier *= 0.8  # Penalty for long notice
    elif notice_days <= 30:
        multiplier *= 1.1  # Bonus for immediate joiners
        
    # 3. GitHub Activity (Proves they actually code)
    github = signals.get('github_activity_score', -1)
    if github > 50:
        multiplier *= 1.05
        
    # 4. Open to work flag
    if signals.get('open_to_work_flag', False):
        multiplier *= 1.05
        
    # Cap the multiplier so it doesn't distort the semantic score too much
    return min(1.25, multiplier)