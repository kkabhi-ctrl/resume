def calculate_final_intelligence_index(entities, verification, fraud, domain_info, raw_text):
    """
    Industrial Layered Scoring Engine - Mathematical Reform.
    Formula: Identity (20%) + Capability (30%) + Activity (20%) + Consistency (20%)
    Includes Fraud Penalties and AI Consensus Modifiers.
    Prevents scoring collapse via graceful degradation of layers.
    """
    domain = domain_info.get("domain", "General")
    
    # 1. Identity Layer (20%)
    # Components: Email Trust + LinkedIn Status + Name Similarity
    id_verif = verification.get("identity_verification", {})
    email_trust = verification.get("email_trust", {})
    ipqs = email_trust.get("ipqs", {})
    
    email_score = (100 - ipqs.get("fraud_score", 0)) if ipqs.get("status") != "skipped" else 50
    linkedin_score = id_verif.get("slug_risk_score", 0) # This is a risk score, needs inversion
    linkedin_val = 100 - linkedin_score
    name_similarity = id_verif.get("identity_match_score", 80)
    
    identity_layer_score = (email_score * 0.4) + (linkedin_val * 0.3) + (name_similarity * 0.3)

    # 2. Capability Layer (30%)
    # Components: Skill Alignment + Certifications + Repo Evidence
    alignment = verification.get("alignment_evidence", {})
    skill_alignment = alignment.get("alignment_score", 0)
    
    certifications = entities.get("certifications", [])
    cert_bonus = min(100, len(certifications) * 20) if certifications else 0
    
    # If tech domain, skill_alignment is already fused with GH evidence.
    capability_layer_score = (skill_alignment * 0.8) + (cert_bonus * 0.2)

    # 3. Activity Layer (20%)
    # Components: Repo Recency + Maturity + Employment Stability
    gh = verification.get("api_signals", {}).get("github", {})
    metrics = gh.get("metrics", {})
    
    repo_recency = metrics.get("activity_score", 30)
    maturity = metrics.get("account_maturity_score", 30)
    
    # Employment stability (Mocked for now based on exp length)
    experience = entities.get("experience", [])
    stability = min(100, len(experience) * 10) if experience else 50
    
    activity_layer_score = (repo_recency * 0.4) + (maturity * 0.4) + (stability * 0.2)

    # 4. Consistency Layer (20%)
    # Components: Timeline Integrity + Formatting/Pattern Score
    # For now, baseline or inferred from fraud flags
    consistency_val = 85
    fraud_flags = str(fraud.get("flags", []))
    if "Timeline" in fraud_flags: consistency_val -= 40
    if "Structural" in fraud_flags: consistency_val -= 20
    
    consistency_layer_score = consistency_val

    # 5. Base Reliability Index Calculation
    base_ri = (
        (identity_layer_score * 0.20) +
        (capability_layer_score * 0.30) +
        (activity_layer_score * 0.20) +
        (consistency_layer_score * 0.20)
    )

    # 6. Penalties & Modifiers
    fraud_prob = fraud.get("fraud_probability", 0)
    fraud_penalty = (fraud_prob * 0.6) # Moderate penalty scaling
    
    # AI Consensus Modifier
    # Logic: If disagreement (-15 conf, -5% reliability)
    extraction_meta = entities.get("extraction_meta", {})
    consensus_score = extraction_meta.get("consensus_score", 80)
    
    consensus_penalty = 0
    if consensus_score < 60: # Threshold for disagreement
        consensus_penalty = 5.0
        
    final_ri = round(max(0, min(100, base_ri - fraud_penalty - consensus_penalty)), 1)

    # 7. Fault-Tolerant Risk Labeling
    # Logic: Derive from RI + Fraud Override
    risk_level = "low"
    if final_ri < 30: risk_level = "high"
    elif final_ri < 60: risk_level = "medium"
    
    if fraud_prob > 70: risk_level = "high" # Override rule

    # 8. System Confidence (Modified by Consensus)
    # Formula: (Extraction Conf * 0.3) + (API Coverage * 0.4) + (Consensus Score * 0.3)
    extraction_conf = extraction_meta.get("confidence", 0.9) * 100
    
    # API Coverage Calculation
    api_signals = verification.get("api_signals", {})
    active_apis = [k for k, v in api_signals.items() if v.get("exists") or v.get("status") == "success"]
    api_coverage_ratio = (len(active_apis) / 4) * 100 # Assuming 4 target APIs (GH, SO, Hunter, IPQS)
    
    system_confidence = (
        (extraction_conf * 0.3) +
        (api_coverage_ratio * 0.4) +
        (consensus_score * 0.3)
    )

    return {
        "reliability_index": final_ri,
        "risk_level": risk_level,
        "system_confidence": round(system_confidence),
        "reasoning_brief": generate_structured_reasoning(final_ri, domain, fraud, verification, consensus_score),
        "layers": {
            "identity": round(identity_layer_score, 1),
            "capability": round(capability_layer_score, 1),
            "activity": round(activity_layer_score, 1),
            "consistency": round(consistency_layer_score, 1)
        }
    }

def generate_structured_reasoning(ri, domain, fraud, verification, consensus):
    """Industrial Structured Reasoning Brief (XAI)."""
    email_status = verification.get("email_trust", {}).get("ipqs", {}).get("deliverability", "Unknown")
    api_status = "Suboptimal"
    active_apis = [k for k, v in verification.get("api_signals", {}).items() if v.get("exists")]
    if len(active_apis) >= 2: api_status = "Robust"
    
    brief = f"Intelligence Pulse complete. Domain classified as {domain}. "
    brief += f"External Verification: {api_status} ({len(active_apis)} sources). "
    brief += f"Email Integrity: {email_status}. "
    brief += f"AI Consensus: {'Agreement' if consensus >= 70 else 'Contested'}. "
    brief += f"Fraud Probability: {fraud.get('fraud_probability', 0)}%. "
    
    if ri > 75: brief += "Verdict: High-fidelity professional profile."
    elif ri > 40: brief += "Verdict: Moderate reliability; supplemental verification recommended."
    else: brief += "Verdict: High-risk profile with critical evidence voids."
    
    return brief
