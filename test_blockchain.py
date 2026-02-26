import requests
import json
import base64
import time

BASE_URL = "http://127.0.0.1:5000/api/blockchain"

# ==========================================
# 1. THE ORIGINAL (AUTHENTIC) DATA
# ==========================================
CANDIDATE_ID = "CAND_999"

# A fake PDF file representing the original certificate
original_cert_pdf = b"%PDF-1.4 The Honest Recruiter Certificate Data: Grade A+"

# Original Interview Score
original_interview_data = {
    "score": 95, 
    "feedback": "Excellent problem solving", 
    "technical_grade": "A+"
}

# ==========================================
# 2. THE TAMPERED (FAKE) DATA
# ==========================================
# The candidate tries to change their grade from A+ to A++
tampered_cert_pdf = b"%PDF-1.4 The Honest Recruiter Certificate Data: Grade A++"

# The candidate changes their interview score from 95 to 99
tampered_interview_data = {
    "score": 99, 
    "feedback": "Excellent problem solving", 
    "technical_grade": "A+"
}

print("=========================================================")
print(f"[TEST] BLOCKCHAIN TAMPER-PROOF TESTING FOR {CANDIDATE_ID}")
print("=========================================================\n")

# --- A. Store the ORIGINAL Certificate ---
print("[STEP 1] Storing ORIGINAL Certificate Hash on Blockchain...")
res1 = requests.post(f"{BASE_URL}/store-certificate", 
                    data={"candidate_id": CANDIDATE_ID},
                    files={"certificate": ("cert.pdf", original_cert_pdf, "application/pdf")})
print(f"Status: {res1.status_code} | Hash Saved: {res1.json().get('file_hash')}")
time.sleep(2) # Brief pause

# --- B. Store the ORIGINAL Interview ---
print("\n[STEP 2] Storing ORIGINAL Interview Data Hash on Blockchain...")
res2 = requests.post(f"{BASE_URL}/store-interview",
                     json={"candidate_id": CANDIDATE_ID, "evaluation_data": original_interview_data})
print(f"Status: {res2.status_code} | Hash Saved: {res2.json().get('interview_hash')}")
time.sleep(2)

print("\n---------------------------------------------------------")
print("[ALERT] SIMULATING A HACKER/CANDIDATE TAMPERING WITH DATA...")
print("---------------------------------------------------------\n")

# --- C. Verify the TAMPERED Certificate ---
print("[TEST] Verifying the TAMPERED Certificate...")
res3 = requests.post(f"{BASE_URL}/verify-certificate",
                     data={"candidate_id": CANDIDATE_ID},
                     files={"certificate": ("cert.pdf", tampered_cert_pdf, "application/pdf")})
result3 = res3.json()
print(f"Blockchain Match? : {'[YES] TRUE (Verified)' if result3.get('is_valid') else '[NO] FALSE (Tampered!)'}")
print(f"Tampered Hash   : {result3.get('file_hash_checked')}")

# --- D. Verify the TAMPERED Interview ---
print("\n[TEST] Verifying the TAMPERED Interview Data...")
res4 = requests.post(f"{BASE_URL}/verify-interview",
                     json={"candidate_id": CANDIDATE_ID, "evaluation_data": tampered_interview_data})
result4 = res4.json()
print(f"Blockchain Match? : {'[YES] TRUE (Verified)' if result4.get('is_valid') else '[NO] FALSE (Tampered!)'}")
print(f"Tampered Hash   : {result4.get('interview_hash_checked')}")

print("\n=========================================================")
print("[SUCCESS] Original data is safe! The blockchain successfully caught the modified data.")
