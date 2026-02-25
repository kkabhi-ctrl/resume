import re

def verify_capabilities(resume_text, github_data):
    """
    Layer 2: Capability Intelligence
    Deep skill verification comparing resume claims vs GitHub evidence.
    """
    # 1. Extract claimed skills (Basic set for extraction from resume)
    # In a full version, we'd use a larger dictionary or an NLP model
    common_skills = {
        "python", "javascript", "react", "machine learning", "nlp", "blockchain", 
        "solidity", "rust", "go", "java", "tensorflow", "pytorch", "aws", "docker",
        "deep learning", "computer vision", "cv", "flask", "django", "node.js"
    }
    claimed_skills = [s for s in common_skills if s in resume_text.lower()]
    
    # 2. Extract Evidence from GitHub
    github_evidence = {
        "languages": [l.lower() for l in github_data.get("languages", [])],
        "topics": [],
        "keywords": set()
    }
    
    if github_data.get("exists"):
        for repo in github_data.get("repos", []):
            github_evidence["topics"].extend([t.lower() for t in repo.get("topics", [])])
            desc = repo.get("description") or ""
            github_evidence["keywords"].update(re.findall(r'\w+', desc.lower()))
    
    # 3. Compute Alignment
    verified_skills = []
    unverified_claims = []
    
    for skill in claimed_skills:
        # Check in languages, topics, or description keywords
        if (skill in github_evidence["languages"] or 
            skill in github_evidence["topics"] or 
            any(skill in kw for kw in github_evidence["keywords"])):
            verified_skills.append(skill)
        else:
            unverified_claims.append(skill)
            
    # 4. Scoring Logic
    alignment_score = 0
    if claimed_skills:
        alignment_score = (len(verified_skills) / len(claimed_skills)) * 100
    
    risk_flags = []
    if len(unverified_claims) > len(verified_skills) and len(claimed_skills) > 3:
        risk_flags.append(f"High ratio of unverified skills ({len(unverified_claims)} claims without evidence)")
    
    if "python" not in github_evidence["languages"] and ("machine learning" in claimed_skills or "nlp" in claimed_skills):
        risk_flags.append("Claims AI/ML expertise but no Python evidence on GitHub")
        alignment_score *= 0.7 # Penalty

    confidence = 90 if github_data.get("exists") else 40
    
    reasoning = f"Verified {len(verified_skills)} of {len(claimed_skills)} technical claims. "
    if verified_skills:
        reasoning += f"Strong evidence found for: {', '.join(verified_skills[:3])}. "
    if unverified_claims:
        reasoning += f"Missing evidence for: {', '.join(unverified_claims[:3])}."

    return {
        "raw_score": round(alignment_score),
        "confidence": confidence,
        "reasoning": reasoning,
        "risk_flags": risk_flags,
        "details": {
            "claimed_skills": claimed_skills,
            "verified_skills": verified_skills,
            "unverified_claims": unverified_claims,
            "alignment_ratio": round(len(verified_skills)/len(claimed_skills) if claimed_skills else 0, 2)
        }
    }
