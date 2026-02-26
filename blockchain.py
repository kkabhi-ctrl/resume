import os
import json
import hashlib
from dotenv import load_dotenv
from web3 import Web3

load_dotenv()

# Load mapping environment variables
INFURA_URL = os.getenv("INFURA_URL")
PRIVATE_KEY = os.getenv("PRIVATE_KEY")
CONTRACT_ADDRESS = os.getenv("CONTRACT_ADDRESS")

# Initialize Web3 Provider
w3 = Web3(Web3.HTTPProvider(INFURA_URL))

# Ensure connection is established
if not w3.is_connected():
    print("Failed to connect to Ethereum Network via Infura")

# Setup Account from Private Key
try:
    account = w3.eth.account.from_key(PRIVATE_KEY)
except Exception as e:
    print(f"Error loading private key: {e}")
    account = None

# Load the Contract ABI
current_dir = os.path.dirname(os.path.abspath(__file__))
with open(os.path.join(current_dir, "contract_abi.json"), "r") as f:
    CONTRACT_ABI = json.load(f)

# Initialize Contract Instance
if CONTRACT_ADDRESS and w3.is_connected() and account:
    contract = w3.eth.contract(address=CONTRACT_ADDRESS, abi=CONTRACT_ABI)
else:
    contract = None

def get_hash(data: bytes | str) -> bytes:
    """Generate SHA256 bytes32 hash of input data."""
    if isinstance(data, str):
        data = data.encode('utf-8')
    return hashlib.sha256(data).digest()

def store_certificate_hash(candidate_id: str, file_hash: bytes) -> dict:
    """Store certificate hash to Sepolia blockchain."""
    if not contract or not account:
        return {"success": False, "error": "Blockchain module not configured"}
    
    try:
        transaction = contract.functions.storeCertificateHash(candidateId=candidate_id, fileHash=file_hash).build_transaction({
            "from": account.address,
            "nonce": w3.eth.get_transaction_count(account.address, 'pending'),
            "gas": 100000,
            "gasPrice": w3.eth.gas_price
        })

        signed_txn = w3.eth.account.sign_transaction(transaction, private_key=PRIVATE_KEY)
        txn_hash = w3.eth.send_raw_transaction(signed_txn.raw_transaction)
        
        # Optionally, wait for receipt, but block time is long so we return hash immediately
        # w3.eth.wait_for_transaction_receipt(txn_hash)
        
        return {
            "success": True, 
            "transaction_hash": txn_hash.hex(),
            "candidate_id": candidate_id,
            "file_hash": "0x" + file_hash.hex()
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

def verify_certificate_hash(candidate_id: str, file_hash: bytes) -> dict:
    """Verify certificate hash against Sepolia blockchain."""
    if not contract:
        return {"success": False, "error": "Blockchain module not configured"}
    
    try:
        is_valid = contract.functions.verifyCertificateHash(candidateId=candidate_id, fileHash=file_hash).call()
        return {
            "success": True,
            "candidate_id": candidate_id,
            "is_valid": is_valid,
            "file_hash_checked": "0x" + file_hash.hex()
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

def store_interview_hash(candidate_id: str, interview_hash: bytes) -> dict:
    """Store interview evaluation hash to Sepolia blockchain."""
    if not contract or not account:
        return {"success": False, "error": "Blockchain module not configured"}

    try:
        transaction = contract.functions.storeInterviewHash(candidateId=candidate_id, interviewHash=interview_hash).build_transaction({
            "from": account.address,
            "nonce": w3.eth.get_transaction_count(account.address, 'pending'),
            "gas": 100000,
            "gasPrice": w3.eth.gas_price
        })

        signed_txn = w3.eth.account.sign_transaction(transaction, private_key=PRIVATE_KEY)
        txn_hash = w3.eth.send_raw_transaction(signed_txn.raw_transaction)
        
        return {
            "success": True, 
            "transaction_hash": txn_hash.hex(),
            "candidate_id": candidate_id,
            "interview_hash": "0x" + interview_hash.hex()
        }
    except Exception as e:
        return {"success": False, "error": str(e)}

def verify_interview_hash(candidate_id: str, interview_hash: bytes) -> dict:
    """Verify interview evaluation hash against Sepolia blockchain."""
    if not contract:
        return {"success": False, "error": "Blockchain module not configured"}

    try:
        is_valid = contract.functions.verifyInterviewHash(candidateId=candidate_id, interviewHash=interview_hash).call()
        return {
            "success": True,
            "candidate_id": candidate_id,
            "is_valid": is_valid,
            "interview_hash_checked": "0x" + interview_hash.hex()
        }
    except Exception as e:
        return {"success": False, "error": str(e)}
