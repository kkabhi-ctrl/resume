import re

# Known free email providers (not necessarily unprofessional, but not corporate)
FREE_PROVIDERS = {
    'gmail.com', 'yahoo.com', 'hotmail.com', 'outlook.com', 'aol.com',
    'icloud.com', 'me.com', 'mac.com', 'protonmail.com', 'zoho.com',
    'yandex.com', 'mail.com', 'gmx.com'
}

def verify_email_professionalism(email):
    """
    Offline Email Validation (Replacing Hunter.io).
    Verifies if an email is syntactically valid and checks domain type.
    """
    if not email or "@" not in email:
        return {"status": "skipped", "confidence": 0}

    # 1. Basic Syntax Check
    email = email.lower().strip()
    is_valid_syntax = bool(re.match(r'^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$', email))
    
    if not is_valid_syntax:
        return {
            "status": "invalid",
            "result": "undeliverable",
            "score": 0,
            "is_webmail": False,
            "confidence": 100,
            "reasoning": f"Email {email} fails basic syntax validation."
        }

    domain = email.split('@')[1]
    is_webmail = domain in FREE_PROVIDERS
    
    # 2. Heuristic Scoring
    # Custom domains get 95%, Free providers get 75%
    quality_score = 75 if is_webmail else 95
    
    return {
        "status": "valid",
        "result": "deliverable",  # Assumed deliverable if syntax is valid for offline check
        "score": quality_score,
        "is_webmail": is_webmail,
        "confidence": 80, # Lower confidence than a real API check
        "reasoning": f"Email {email} syntax valid. Domain '{domain}' is_webmail: {is_webmail}. Assigned score: {quality_score}%."
    }
