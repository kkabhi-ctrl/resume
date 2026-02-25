from datetime import datetime

def analyze_behavior(github_data):
    """
    Layer 3: Behavioral Intelligence
    Analyzes GitHub activity, recency, and classification.
    """
    if not github_data.get("exists"):
        return {
            "raw_score": 0,
            "confidence": 30,
            "reasoning": "No GitHub profile exists for behavioral analysis.",
            "risk_flags": ["Missing behavioral data source"],
            "details": {}
        }
        
    # 1. Activity Recency
    repos = github_data.get("repos", [])
    last_commit_date = None
    if repos:
        # Find the most recent 'updated_at' date
        updates = [datetime.strptime(r["updated_at"], "%Y-%m-%dT%H:%M:%SZ") for r in repos if r.get("updated_at")]
        if updates:
            last_commit_date = max(updates)
            
    r_score = 0
    classification = "Inactive"
    days_since_active = 999
    
    if last_commit_date:
        delta = datetime.now() - last_commit_date
        days_since_active = delta.days
        
        if days_since_active < 30:
            classification = "Consistently Active"
            r_score = 100
        elif days_since_active < 180:
            classification = "Occasionally Active"
            r_score = 70
        elif days_since_active < 365:
            classification = "Lapsed Active"
            r_score = 40
        else:
            classification = "Inactive"
            r_score = 10
            
    # 2. Behavioral Risk
    risk_flags = []
    if classification == "Inactive":
        risk_flags.append("Candidate profile shows no repository updates in over a year")
    
    # Check for "Inflation" (High repos, low followers)
    repos_count = github_data.get("repos_count", 0)
    followers = github_data.get("followers", 0)
    if repos_count > 20 and followers < 2:
        risk_flags.append("Suspiciously high repository count with minimal social traction (Followers)")
        r_score *= 0.8
        
    reasoning = f"Candidate is classified as '{classification}' based on GitHub signals. "
    if last_commit_date:
        reasoning += f"Last public activity was {days_since_active} days ago."
    else:
        reasoning += "No public activity timestamps found."

    return {
        "raw_score": round(r_score),
        "confidence": 85,
        "reasoning": reasoning,
        "risk_flags": risk_flags,
        "details": {
            "classification": classification,
            "days_since_active": days_since_active,
            "repos_count": repos_count,
            "followers": followers
        }
    }
