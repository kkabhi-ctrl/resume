import requests
import time

BASE_URL = "http://127.0.0.1:5000"
CANDIDATE_ID = "SCAN_TRUSTLESS_1001"

print(f"--- 1. INSTITUTION WORKFLOW: Storing Original Certificate for {CANDIDATE_ID} ---")
original_pdf = b"%PDF-1.4 The Honest Recruiter Certificate Data: Trustless Verification PASS"
res1 = requests.post(f"{BASE_URL}/store-original-certificate", 
                    data={"candidate_id": CANDIDATE_ID},
                    files={"certificate": ("cert.pdf", original_pdf, "application/pdf")})
                    
print("Institution Anchor Response:", res1.json())
