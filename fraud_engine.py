import re

def detect_fraud_anomalies(resume_text, github_data, intelligence_layers):
    """
    Intelligent Fraud Detection Engine.
    Detects buzzword density, skill stuffing, and evidence gaps.
    """
    risk_flags = []
    fraud_probability = 0
    
    # 1. Buzzword Density
    buzzwords = ["synergy", "dynamic", "motivated", "impactful", "leveraged", "streamlined", "visionary", "thought leader"]
    found_buzz = [b for b in buzzwords if b in resume_text.lower()]
    words_count = len(resume_text.split())
    density = (len(found_buzz) / (words_count / 100)) if words_count > 0 else 0
    
    if density > 5:
        risk_flags.append(f"High buzzword density ({round(density, 1)} per 100 words)")
        fraud_probability += 20

    # 2. Skill Stuffing (Repetition)
    matches = re.findall(r'\b\w{5,}\b', resume_text.lower()) # Long words
    word_freq = {}
    for m in matches:
        word_freq[m] = word_freq.get(m, 0) + 1
    
    stuffed_skills = [w for w, c in word_freq.items() if c > 10]
    if stuffed_skills:
        risk_flags.append(f"Potential skill stuffing detected: {', '.join(stuffed_skills[:3])}")
        fraud_probability += 15

    # 3. Evidence Gaps (Capability vs Claims)
    capability = intelligence_layers.get("capability", {})
    if capability.get("raw_score", 100) < 30 and len(capability.get("details", {}).get("claimed_skills", [])) > 5:
        risk_flags.append("Significant gap between claimed skills and public evidence (Expertise Inflation)")
        fraud_probability += 30

    # 4. Identity Consistency
    identity = intelligence_layers.get("identity", {})
    if not identity.get("details", {}).get("reachable") and not github_data.get("exists"):
        risk_flags.append("Zero verifiable external presence (High anonymity risk)")
        fraud_probability += 25

    # Risk Level Classification
    risk_level = "low"
    if fraud_probability >= 60: risk_level = "high"
    elif fraud_probability >= 30: risk_level = "medium"

    reasoning = f"Fraud probability is {fraud_probability}%. "
    if risk_flags:
        reasoning += f"Detected {len(risk_flags)} potential anomaly signals."
    else:
        reasoning += "No significant fraud signals detected."

    return {
        "fraud_probability": min(100, fraud_probability),
        "risk_level": risk_level,
        "reasoning": reasoning,
        "risk_flags": risk_flags
    }
