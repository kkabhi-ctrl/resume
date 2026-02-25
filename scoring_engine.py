def calculate_overall_reliability(layers, fraud_data):
    """
    Scoring Engine: Confidence Calibration & Layered Index.
    Weights: 30% Identity, 25% Capability, 20% Behavioral, 15% Consistency, 10% Format.
    """
    
    identity = layers.get("identity", {})
    capability = layers.get("capability", {})
    behavioral = layers.get("behavioral", {})
    consistency = layers.get("consistency", {})
    
    # 1. Layered Reliability Index
    # Weights: 30, 25, 20, 15, 10 (Format set to 80 default if email/parsing works)
    format_score = 80
    
    overall_index = (
        (identity.get("raw_score", 0) * 0.30) +
        (capability.get("raw_score", 0) * 0.25) +
        (behavioral.get("raw_score", 0) * 0.20) +
        (consistency.get("raw_score", 0) * 0.15) +
        (format_score * 0.10)
    )
    
    # 2. Confidence Calibration Engine
    # Depends on evidence coverage and extraction certainty
    # Formula: Mean of layer confidences * coverage factor
    raw_confidences = [
        identity.get("confidence", 0),
        capability.get("confidence", 0),
        behavioral.get("confidence", 0),
        consistency.get("confidence", 0)
    ]
    avg_confidence = sum(raw_confidences) / len(raw_confidences)
    
    # Evidence Coverage Factor
    platforms = 0
    if identity.get("details", {}).get("reachable"): platforms += 1
    if behavioral.get("raw_score", 0) > 0: platforms += 1
    
    coverage_factor = 0.7 + (platforms * 0.15) # 0.7 to 1.0
    final_confidence = min(100, avg_confidence * coverage_factor)

    # 3. Explainable AI Summary Generator
    summary = generate_reasoning_summary(layers, fraud_data, overall_index)

    return {
        "identity_score": identity.get("raw_score", 0),
        "capability_score": capability.get("raw_score", 0),
        "behavioral_score": behavioral.get("raw_score", 0),
        "consistency_score": consistency.get("raw_score", 0),
        "format_score": format_score,
        "overall_index": round(overall_index, 1),
        "confidence": round(final_confidence),
        "reasoning_summary": summary,
        "risk_level": fraud_data.get("risk_level", "low")
    }

def generate_reasoning_summary(layers, fraud_data, score):
    """
    Synthesizes layer reasoning into a professional brief.
    """
    identity = layers.get("identity", {})
    capability = layers.get("capability", {})
    behavioral = layers.get("behavioral", {})
    
    status = "high" if score > 75 else "moderate" if score > 50 else "low"
    
    brief = f"This profile shows {status} reliability (Score: {round(score)}). "
    
    if identity.get("raw_score", 0) < 50:
        brief += "LinkedIn identity match is weak. "
    else:
        brief += "Identity is well-verified via social handles. "
        
    if capability.get("raw_score", 0) < 40:
        brief += "Significant skill-to-evidence gaps found: claimed expertise lacks GitHub validation. "
    elif capability.get("raw_score", 0) > 80:
        brief += "Technical skills are exceptionally well-supported by public repositories. "

    if behavioral.get("details", {}).get("classification") == "Inactive":
        brief += "However, technical activity has stalled recently."
    elif behavioral.get("details", {}).get("classification") == "Consistently Active":
        brief += "Candidate maintains a highly active coding record."

    if fraud_data.get("risk_level") == "high":
        brief += " WARNING: High fraud probability based on anomaly signals."

    return brief
