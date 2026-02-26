from datetime import datetime

def calculate_reliability_index(resume_data, github_data, linkedin_data, fraud_data, intelligence_results):
    """
    3-Layer Reliability Index: Authenticity, Consistency, Capability.
    """
    # 1. Authenticity Score (Identity + Evidence Match)
    # Max: 100 -> Normalized to 10
    auth_points = 0
    
    # Identity Match (LinkedIn + Resume Name)
    auth_points += linkedin_data.get("linkedin_metrics", {}).get("identity_match_score", 0) * 2.5 # Max 25
    
    # Evidence Match (Skill Alignment)
    auth_points += intelligence_results.get("skill_alignment", {}).get("score", 0) # Max 25
    
    # Format & Link Integrity
    if resume_data.get("email"): auth_points += 10
    if github_data.get("exists"): auth_points += 15
    if linkedin_data.get("exists"): auth_points += 15
    
    # Identity Match Bonus (GitHub)
    if github_data.get("exists") and not any("GitHub Name mismatch" in f for f in fraud_data.get("fraud_flags", [])):
        auth_points += 10
        
    authenticity_score = min(100, auth_points)

    # 2. Consistency Score (Timeline + Writing Patterns)
    # Max: 100
    const_points = 0
    const_points += intelligence_results.get("timeline", {}).get("score", 0) * 2 # Max 50
    const_points += intelligence_results.get("writing", {}).get("score", 0) * 2 # Max 50
    
    # Cross-Source Identity Match (GitHub Username vs Email Username)
    # (Simple logic: if first part of email is in GitHub username)
    email_user = resume_data.get("email", "").split('@')[0].lower()
    gh_user = github_data.get("username", "").lower()
    if email_user and gh_user and (email_user in gh_user or gh_user in email_user):
        const_points += 10 # Consistency Bonus
        
    consistency_score = min(100, const_points)

    # 3. Capability Score (Technical Level + Activity)
    # Max: 100
    cap_points = 0
    capability = intelligence_results.get("capability", {})
    if capability.get("technical_level") == "Advanced": cap_points += 50
    elif capability.get("technical_level") == "Intermediate": cap_points += 30
    else: cap_points += 10
    
    # GitHub Activity
    if github_data.get("exists"):
        cap_points += min(25, github_data.get("repos_count", 0) * 2)
        cap_points += min(25, github_data.get("followers", 0) * 5)
        
    capability_score = min(100, cap_points)

    # 4. Overall Reliability Index (Weighted Average)
    # Weight: Authenticity (40%), Consistency (30%), Capability (30%)
    overall_index = (authenticity_score * 0.4) + (consistency_score * 0.3) + (capability_score * 0.3)
    
    # Apply Fraud Penalty
    penalty = fraud_data.get("risk_score", 0)
    final_reliability = max(0.0, min(100.0, overall_index - penalty))
    
    return {
        "authenticity_score": authenticity_score,
        "consistency_score": consistency_score,
        "capability_score": capability_score,
        "reliability_index": final_reliability,
        "technical_level": capability.get("technical_level", "Unknown"),
        "verified_tech_stack": intelligence_results.get("skill_alignment", {}).get("verified_tech_stack", [])
    }
