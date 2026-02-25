def calculate_reliability_production(entities, verification, fraud, domain_info):
    """
    Production Scoring & Reasoning Service.
    Weights: Identity 25%, Capability 25%, Behavioral 20%, Consistency 15%, Format 10%, Fraud Adjust.
    """
    # 1. Layer Scores
    id_score = verification["identity_verification"].get("raw_score", 0)
    
    # Capability Score (Verified vs Claimed)
    cap_score = 50 # Baseline
    if entities.get("skills"):
        gh_ev = verification.get("platform_evidence", {}).get("github", {})
        if gh_ev.get("exists"):
            gh_langs = [l.lower() for l in gh_ev.get("languages", [])]
            overlap = [s for s in entities["skills"] if s.lower() in gh_langs]
            cap_score = (len(overlap) / len(entities["skills"]) * 100) if entities["skills"] else 50
    
    # Behavioral (Activity)
    beh_score = 40
    github_ev = verification.get("platform_evidence", {}).get("github", {})
    if github_ev.get("exists"):
        if github_ev.get("repos_count", 0) > 10: beh_score += 30
        if github_ev.get("followers", 0) > 5: beh_score += 30
    beh_score = min(100, beh_score)

    # Consistency
    cons_score = 80 # Default if no anomalies
    if len(fraud.get("flags", [])) > 2: cons_score -= 30
    
    # Format
    format_score = 90
    
    # 2. Overall Reliability Index
    ri = (id_score * 0.25) + (cap_score * 0.25) + (beh_score * 0.20) + (cons_score * 0.15) + (format_score * 0.10)
    
    # Apply Fraud Penalty
    final_ri = max(0, ri - (fraud.get("fraud_probability", 0) * 0.5))

    # 3. Confidence Score
    # Coverage: How many platforms verified?
    platforms = 0
    if verification["identity_verification"].get("details", {}).get("reachable"): platforms += 1
    if github_ev.get("exists"): platforms += 1
    
    coverage = (platforms / 2) * 100
    confidence = (coverage * 0.4) + (format_score * 0.2) + (domain_info.get("confidence", 0) * 40)

    # 4. Explainable AI Summary
    summary = generate_production_summary(final_ri, domain_info["domain"], fraud, verification)

    return {
        "reliability_index": round(final_ri, 1),
        "confidence_score": round(confidence),
        "layer_breakdown": {
            "identity": id_score,
            "capability": round(cap_score),
            "behavioral": beh_score,
            "consistency": cons_score,
            "format": format_score
        },
        "reasoning_summary": summary
    }

def generate_production_summary(score, domain, fraud, verif):
    level = "High" if score > 75 else "Moderate" if score > 50 else "Low"
    brief = f"This profile demonstrates {level} reliability in the {domain} domain. "
    
    if fraud.get("fraud_probability", 0) > 30:
        brief += f"Caution: {len(fraud.get('flags', []))} anomaly signals detected. "
    else:
        brief += "Carrier consistency and digital identity are well-aligned. "
        
    if verif.get("platform_evidence", {}).get("github", {}).get("exists"):
        brief += "Evidence-supported technical capabilities found on GitHub."
    
    return brief
