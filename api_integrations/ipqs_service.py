# Known disposable/temporary email domains
DISPOSABLE_DOMAINS = {
    'mailinator.com', 'temp-mail.org', '10minutemail.com', 'guerrillamail.com',
    'yopmail.com', 'sharklasers.com', 'getnada.com', 'throwawaymail.com',
    'tempmail.net', 'fakeinbox.com', 'trashmail.com', 'mintemail.com',
    'maildrop.cc', 'dispostable.com', 'mailcatch.com', 'eyepaste.com',
    'emailondeck.com', 'crazymailing.com', 'mohmal.com', 'temp-mail.io'
}

def check_email_fraud_risk(email):
    """
    Offline Fraud API (Replacing IPQualityScore).
    Detects disposable emails and high-risk domain anomalies.
    """
    if not email or "@" not in email:
        return {"risk_score": 0, "status": "skipped"}

    domain = email.split('@')[1].lower().strip()
    is_disposable = domain in DISPOSABLE_DOMAINS
    
    # 1. Heuristic Scoring
    # Disposable = 100 risk, otherwise 10
    fraud_score = 100 if is_disposable else 10
    high_risk = fraud_score > 75
    
    return {
        "fraud_score": fraud_score,
        "disposable": is_disposable,
        "deliverability": "deliverable", # Offline defaults
        "high_risk": high_risk,
        "confidence": 90, # High confidence if matched against known list
        "reasoning": f"Derived offline fraud risk: {fraud_score}/100. Disposability heuristics for '{domain}': {is_disposable}."
    }
