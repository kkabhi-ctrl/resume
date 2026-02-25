import re
from datetime import datetime

def analyze_consistency(resume_text, github_data):
    """
    Layer 4: Consistency Intelligence
    Audits timeline alignment and platform consistency.
    """
    # 1. Timeline Consistency
    # Extract years from resume
    years = [int(y) for y in re.findall(r'\b(19\d{2}|20\d{2})\b', resume_text)]
    claim_years_exp = 0
    if years:
        claim_years_exp = max(years) - min(years)
        
    # GitHub Account Age
    gh_creation_year = None
    if github_data.get("exists") and github_data.get("created_at"):
        gh_creation_year = datetime.strptime(github_data["created_at"], "%Y-%m-%dT%H:%M:%SZ").year
        
    # 2. Detect Anomalies
    anomaly_flags = []
    consistency_score = 100
    
    if gh_creation_year and years:
        # If they claim 10 years experience but GitHub is only 1 year old
        if claim_years_exp > 5 and (datetime.now().year - gh_creation_year) < 2:
            anomaly_flags.append("Claimed long-term experience but public technical profile is very recent")
            consistency_score -= 20
            
    # Platform Consistency (Skills vs Repos)
    # Check if 'full-stack' or 'backend' is claimed but only frontend repos exist
    is_frontend_heavy = False
    langs = [l.lower() for l in github_data.get("languages", [])]
    if langs and all(l in ["html", "css", "javascript", "typescript"] for l in langs):
        is_frontend_heavy = True
        
    if is_frontend_heavy and ("backend" in resume_text.lower() or "fullstack" in resume_text.lower().replace("-","")):
        anomaly_flags.append("Claims backend/full-stack expertise but GitHub evidence is frontend-only")
        consistency_score -= 15

    reasoning = f"Timeline consistency score is {consistency_score}%. "
    if claim_years_exp > 0:
        reasoning += f"Detected approximately {claim_years_exp} years of claimed experience."
    if gh_creation_year:
        reasoning += f" GitHub account originated in {gh_creation_year}."

    return {
        "raw_score": round(consistency_score),
        "confidence": 80 if github_data.get("exists") else 50,
        "reasoning": reasoning,
        "risk_flags": anomaly_flags,
        "details": {
            "claimed_years": claim_years_exp,
            "github_creation_year": gh_creation_year,
            "is_frontend_heavy": is_frontend_heavy
        }
    }
