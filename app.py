from runtime_fix import * 

import os
import time
import json
import concurrent.futures
from typing import Any, Dict, List
from flask import Flask, render_template, request, jsonify
from flask_cors import CORS
from dotenv import load_dotenv

# Next-Gen Intelligence Services
from ingestion_service import ingest_document
from domain_service import classify_domain
from extraction_service import extract_entities
from verification_service import verify_external_evidence
from hiring_intelligence_engine import run_intelligence_analysis
from forensic_engine import generate_forensic_report
from ml_engine import predict_fraud_probability
from career_stage_engine import extract_classification_signals
# from ingestion_service.ingest_document import ingest_document
# from domain_service.classify_domain import classify_domain
# from extraction_service.extract_entities import extract_entities
# from verification_service.verify_external_evidence import verify_external_evidence
# from hiring_intelligence_engine.run_intelligence_analysis import run_intelligence_analysis
# from forensic_engine.generate_forensic_report import generate_forensic_report
# from ml_engine.predict_fraud_probability import predict_fraud_probability
# from career_stage_engine.extract_classification_signals import extract_classification_signals
from datetime import datetime

load_dotenv()

app = Flask(__name__)
CORS(app)

ALLOWED_EXTENSIONS = {'pdf'}

def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS

@app.route('/')
def index():
    return render_template('index.html')

@app.route('/scan', methods=['POST'])
def scan_resume():
    """
    Standardized Intelligence Orchestrator.
    Guarantees valid JSON response and handles all errors gracefully.
    Implements per-layer latency tracking.
    """
    overall_start = time.time()
    timing: Dict[str, int] = {
        "extraction": 0,
        "api_calls": 0,
        "ai_analysis": 0,
        "scoring": 0,
        "total": 0
    }
    meta: Dict[str, Any] = {
        "api_calls_used": [],
        "ai_models_used": [],
        "confidence": 0,
        "timing": timing
    }

    try:
        if 'resume' not in request.files:
            return jsonify({"success": False, "data": None, "meta": meta, "error": "No file uploaded"}), 400
        
        file = request.files['resume']
        if file.filename == '' or not allowed_file(file.filename):
            return jsonify({"success": False, "data": None, "meta": meta, "error": "Invalid file type. Upload PDF."}), 400

        file_bytes = file.read()
        
        # 1. Pipeline Alpha: Ingestion (Extraction Time)
        ext_start = time.time()
        ingestion_result = ingest_document(file_bytes, file.filename)
        timing["extraction"] = round((time.time() - ext_start) * 1000) # ms
        
        extraction = ingestion_result["extraction"]
        vision_info = ingestion_result.get("vision", {})

        if not ingestion_result["success"]:
            return jsonify({"success": False, "data": None, "meta": meta, "error": ingestion_result["error"]}), 422

        raw_text = extraction["text"]
        meta["api_calls_used"].append(f"ingestion:{extraction['method']}")
        meta["extraction_detail"] = {
            "method": extraction["method"],
            "confidence": extraction["confidence"],
            "character_count": extraction["character_count"],
            "pages_processed": extraction["pages_processed"],
            "page_type": ingestion_result.get("page_type", "unknown"),
            "vision_status": vision_info.get("status", "not_triggered"),
            "vision_consensus": vision_info.get("consensus_score", 0),
            "field_completeness": vision_info.get("field_completeness", 0),
            "hallucination_flag": vision_info.get("hallucination_flag", False)
        }

        # If vision provided structured data, pass it downstream for richer entity extraction
        vision_structured = vision_info.get("structured_data")


        # 2. Pipeline Beta: Concurrent Intelligence & Verification
        api_start = time.time()
        ai_start = time.time() # Overlapping for now, refined per service

        with concurrent.futures.ThreadPoolExecutor(max_workers=5) as executor:
            # Domain Identification (AI Time Start)
            domain_future = executor.submit(classify_domain, raw_text)
            domain = domain_future.result(timeout=15)
            meta["ai_models_used"].extend(domain.get("models_used", []))

            # Structured Extraction
            extraction_future = executor.submit(extract_entities, raw_text, domain)
            entities = extraction_future.result(timeout=20)
            meta["ai_models_used"].extend(entities.get("extraction_meta", {}).get("models_used", []))
            
            # AI Timing End
            timing["ai_analysis"] = round((time.time() - ai_start) * 1000)

            # Verification & Fraud (API Time)
            verif_future = executor.submit(verify_external_evidence, entities, domain)
            verification = verif_future.result(timeout=30)
            
            # API failure tracking
            for provider, res in verification.get("api_signals", {}).items():
                if res.get("exists") or res.get("status") == "success":
                    meta["api_calls_used"].append(provider)

            timing["api_calls"] = round((time.time() - api_start) * 1000)

        # 3. ML-Based Fraud Detection (ML Core)
        fraud_probability = 50.0 # Default
        try:
            signals = extract_classification_signals(entities, raw_text)
            github_metrics = verification.get("api_signals", {}).get("github", {}).get("metrics", {})
            
            email_addr = entities.get("identity", {}).get("email", "")
            email_domain = email_addr.split("@")[-1].lower() if "@" in email_addr else ""
            
            # Domain Type Resolution
            from forensic_engine.generate_forensic_report import HIGH_TRUST_DOMAINS, CORPORATE_SIGNALS, DISPOSABLE_DOMAINS
            domain_type = "public"
            if any(d in email_domain for d in DISPOSABLE_DOMAINS): domain_type = "disposable"
            elif any(d in email_domain for d in HIGH_TRUST_DOMAINS): domain_type = "university"
            elif any(sig in email_domain for sig in CORPORATE_SIGNALS): domain_type = "corporate"

            ml_input = {
                "structured_claims": {
                    "claimed_years_experience": signals.get("total_exp_years", 0),
                    "skills": entities.get("skills", [])
                },
                "digital_footprint": {
                    "account_created_year": github_metrics.get("account_created_year", datetime.now().year),
                    "repo_count": github_metrics.get("repo_count", 0),
                    "last_commit_days_ago": github_metrics.get("last_commit_days_ago", 999),
                    "top_language": github_metrics.get("top_language", "Unknown")
                },
                "email": {
                    "domain_type": domain_type
                }
            }
            fraud_probability = predict_fraud_probability(ml_input)
        except Exception as ml_err:
            print(f"ML Processing Error: {ml_err}")

        # 4. Pipeline Gamma: Adaptive Hiring Intelligence (Scoring Time)
        score_start = time.time()
        
        target_role = request.form.get("target_role", "")
        job_description = request.form.get("job_description", "")
        
        intelligence = run_intelligence_analysis(
            entities=entities,
            verification_results=verification,
            raw_text=raw_text,
            domain_info=domain,
            extraction_metadata=meta.get("extraction_detail"),
            fraud_probability=fraud_probability,
            target_role=target_role,
            job_description=job_description
        )

        # 5. Practical Forensic Report (Human-Centric Output)
        forensic = generate_forensic_report(
            entities=entities,
            verification_data=verification,
            intelligence_data=intelligence,
            extraction_meta=meta.get("extraction_detail"),
            latency_seconds=(time.time() - overall_start),
            fraud_probability=fraud_probability
        )

        timing["scoring"] = round((time.time() - score_start) * 1000)
        
        # Consolidate Meta
        timing["total"] = round((time.time() - overall_start) * 1000)
        verdict = intelligence.get("verdict", {})
        meta["confidence"] = verdict.get("system_confidence", 0)
        meta["api_calls_used"] = list(set(meta["api_calls_used"]))
        meta["ai_models_used"] = list(set(meta["ai_models_used"]))
        meta["execution_time_sec"] = float(f"{timing['total'] / 1000.0:.2f}")

        # 6. Blockchain Anchoring (Create Digital Footprint immediately)
        candidate_identity = entities.get("identity", {}).get("name", "Unknown_Candidate").replace(" ", "_")
        candidate_id = f"SCAN_{candidate_identity}_{int(time.time())}"
        
        # We will anchor the core intelligence JSON as the "certificate" of truth.
        intelligence_str = json.dumps(intelligence, sort_keys=True)
        intel_hash = blockchain.get_hash(intelligence_str)
        
        # Fire and forget (will block briefly for tx to submit)
        b_receipt = blockchain.store_certificate_hash(candidate_id, intel_hash)

        return jsonify({
            "success": True,
            "data": {
                "candidate": entities.get("identity", {}),
                "domain": domain,
                "intelligence": {
                    "skills": entities.get("skills", []),
                    "experience": entities.get("experience", []),
                    "certifications": entities.get("certifications", [])
                },
                "verification": verification,
                "hiring_intelligence": intelligence,
                "forensic_report": forensic,
                "blockchain_receipt": b_receipt,
                # Include raw structured intelligence for frontend tamper testing
                "raw_intelligence_json": intelligence_str 
            },
            "meta": meta,
            "error": None
        })

    except concurrent.futures.TimeoutError:
        return jsonify({"success": False, "data": None, "meta": meta, "error": "Intelligence Processing Timeout"}), 504
    except Exception as e:
        import traceback
        traceback.print_exc()
        return jsonify({"success": False, "data": None, "meta": meta, "error": f"Internal Engine Fault: {str(e)}"}), 500

@app.route('/report')
def report_view():
    return render_template('report.html')


@app.route('/scan/demo', methods=['GET'])
def demo_scan():
    """
    Demo Mode: returns a complete pre-verified forensic response.
    No file upload required. No API calls. Every field is realistic.
    Powers the hackathon demo button.
    """
    import hashlib, json
    from datetime import datetime, timezone

    demo_report: Dict[str, Any] = {
        "meta": {
            "scan_timestamp": datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ"),
            "latency_seconds": 2.847,
            "system_confidence": 88,
            "report_hash_sha256": ""
        },
        "reliability": {
            "shadow_score": 83.0,
            "risk_level": "Low",
            "stage_classification": "Mid-Level",
            "consensus_status": "High Agreement",
            "components": {
                "github_score": 90,
                "email_score": 90,
                "identity_score": 78
            }
        },
        "identity": {
            "resume_name": "Arjun Mehta",
            "reference_handle": "arjun-mehta",
            "fuzzy_match_score": 84,
            "correspondence_level": "Strong",
            "matching_engine": "rapidfuzz"
        },
        "digital_activity": {
            "github_exists": True,
            "repo_count": 14,
            "account_created_year": 2019,
            "last_commit_days_ago": 5,
            "top_language": "Python",
            "account_age_years": 6,
            "activity_trust_level": "Highly Trusted"
        },
        "email_integrity": {
            "email": "arjun.mehta@infosys.com",
            "domain": "infosys.com",
            "is_disposable": False,
            "domain_reputation": "Corporate Domain",
            "hunter_score": 92,
            "ipqs_fraud_score": 4
        },
        "anomalies": {
            "anomaly_probability": 0,
            "flags": [],
            "flag_count": 0
        },
        "honest_narrative": (
            "Candidate demonstrates strong reliability signals across identity, email, and digital "
            "activity layers. GitHub activity (14 repos, last commit 5d ago) corroborates technical "
            "engagement. Email domain (corporate) adds institutional credibility. "
            "No structural anomalies detected. Hiring risk assessed as Low. "
            "Internal narrative coherence: High Coherence."
        )
    }

    # Compute hash
    hashable = {k: v for k, v in demo_report.items() if k != "meta"}
    demo_report["meta"]["report_hash_sha256"] = hashlib.sha256(
        json.dumps(hashable, sort_keys=True).encode()
    ).hexdigest()

    return jsonify({
        "success": True,
        "data": {
            "candidate": {
                "name": "Arjun Mehta",
                "email": "arjun.mehta@infosys.com",
                "github": "https://github.com/arjun-mehta",
                "linkedin": "https://linkedin.com/in/arjun-mehta"
            },
            "domain": {
                "domain": "Software Engineering",
                "confidence": 94,
                "models_used": ["gemini-pro"]
            },
            "intelligence": {
                "skills": ["Python", "Django", "React", "PostgreSQL", "Docker", "AWS", "FastAPI"],
                "experience": [
                    {"role": "Senior Software Engineer", "company": "Infosys", "start_date": "2022", "end_date": "Present"},
                    {"role": "Software Engineer", "company": "Wipro", "start_date": "2019", "end_date": "2022"}
                ],
                "certifications": ["AWS Solutions Architect Associate", "GCP Professional Data Engineer"]
            },
            "hiring_intelligence": {
                "career_stage": {
                    "stage": "Mid-Level",
                    "confidence": 88,
                    "baseline_score": 65,
                    "description": "3–7 years with specialization"
                },
                "narrative": {
                    "has_education": True,
                    "has_work_history": True,
                    "has_skills": True,
                    "skill_count": 7,
                    "role_count": 2,
                    "certification_count": 2,
                    "timeline_gaps": [],
                    "progression_natural": True,
                    "notes": ["2 progressive roles documented; career timeline visible."]
                },
                "proportionality": {
                    "high_intensity_claims": [],
                    "evidence_markers_found": 8,
                    "project_evidence_hits": 5,
                    "ai_language_detected": False,
                    "ai_language_patterns": [],
                    "inflation_flags": [],
                    "inflation_index": 0,
                    "proportionality_verdict": "Proportionate"
                },
                "consistency": {
                    "flags": [],
                    "date_overlap_detected": False,
                    "rapid_escalation_flag": False,
                    "skill_mention_ratio": 0.71,
                    "coherence_score": 95,
                    "verdict": "High Coherence"
                },
                "external_signals": {
                    "positive_signals": [
                        "GitHub profile verified.",
                        "Active GitHub: activity score 82.",
                        "Email address validated as low-risk."
                    ],
                    "contradictions": [],
                    "neutral_absences": [],
                    "coverage_level": "Strong"
                },
                "core_metrics": {
                    "trust_score": 96.0,
                    "evidence_strength": "Strong",
                    "validation_required_level": "Low"
                },
                "role_match": {
                    "is_evaluated": True,
                    "match_score": 85,
                    "verdict": "High Match",
                    "matched_skills": ["python", "aws", "docker"],
                    "missing_skills": ["kubernetes"]
                },
                "score": {
                    "hiring_index": 87.0,
                    "system_confidence": 88,
                    "baseline_used": 65,
                    "stage": "Mid-Level"
                },
                "verdict": {
                    "full_verdict": (
                        "Profile classified as Mid-Level (confidence: 88%). Evaluation expectations are calibrated accordingly. "
                        "Career progression appears coherent and consistent with the declared stage. "
                        "Claims are proportionate to the level of supporting evidence provided. "
                        "Internal consistency: High Coherence (score: 95/100). "
                        "External signals: GitHub profile verified. Active GitHub: activity score 82. "
                        "Trust Score: 96.0/100. Evidence Strength: Strong. Validation Required: Low. "
                        "Hiring Index: 87.0/100. Dynamic System Confidence: 88%. "
                        "Recommendation: Strong candidate with supporting evidence."
                    ),
                    "verdict_lines": [
                        "Profile classified as Mid-Level (confidence: 88%). Evaluation expectations are calibrated accordingly.",
                        "Career progression appears coherent and consistent with the declared stage.",
                        "Claims are proportionate to the level of supporting evidence provided.",
                        "Internal consistency: High Coherence (score: 95/100).",
                        "External signals: GitHub profile verified. Active GitHub: activity score 82.",
                        "Trust Score: 96.0/100. Evidence Strength: Strong. Validation Required: Low.",
                        "Hiring Index: 87.0/100. Dynamic System Confidence: 88%.",
                        "Recommendation: Strong candidate with supporting evidence."
                    ],
                    "validation_required": "Low",
                    "hiring_index": 87.0,
                    "system_confidence": 88
                }
            },
            "forensic_report": demo_report,
            "blockchain_receipt": {
                "success": True, 
                "transaction_hash": "0xfe3a1b...d9b8e2a",
                "candidate_id": "SCAN_Demo_123",
                "file_hash": "0x5b3c...2f1a"
            },
            "raw_intelligence_json": "{ \"mock\": \"data\" }"
        },
        "meta": {
            "api_calls_used": ["ingestion:pymupdf", "github", "hunter", "ipqs"],
            "ai_models_used": ["gemini-pro", "gemini-vision"],
            "confidence": 88,
            "execution_time_sec": 2.85,
            "timing": {
                "extraction": 210,
                "ai_analysis": 1340,
                "api_calls": 890,
                "scoring": 405,
                "total": 2845
            },
            "extraction_detail": {
                "method": "pymupdf",
                "confidence": 96,
                "character_count": 3420,
                "pages_processed": 2,
                "page_type": "resume",
                "vision_status": "not_triggered",
                "vision_consensus": 0,
                "field_completeness": 92,
                "hallucination_flag": False
            }
        },
        "error": None
    })

# ==============================================================================
# BLOCKCHAIN VERIFICATION MODULE ENDPOINTS
# ==============================================================================
import blockchain
import json

@app.route('/api/blockchain/store-certificate', methods=['POST'])
def store_certificate():
    try:
        if 'certificate' not in request.files or 'candidate_id' not in request.form:
            return jsonify({"success": False, "error": "Missing certificate file or candidate_id"}), 400
        
        file = request.files['certificate']
        candidate_id = request.form['candidate_id']
        file_bytes = file.read()
        
        # Hash the PDF file
        file_hash = blockchain.get_hash(file_bytes)
        
        # Store on Sepolia
        result = blockchain.store_certificate_hash(candidate_id, file_hash)
        if result.get("success"):
            return jsonify(result), 200
        return jsonify(result), 500
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/blockchain/verify-certificate', methods=['POST'])
def verify_certificate():
    try:
        if 'certificate' not in request.files or 'candidate_id' not in request.form:
            return jsonify({"success": False, "error": "Missing certificate file or candidate_id"}), 400
            
        file = request.files['certificate']
        candidate_id = request.form['candidate_id']
        file_bytes = file.read()
        
        # Hash the PDF file
        file_hash = blockchain.get_hash(file_bytes)
        
        # Check against Sepolia
        result = blockchain.verify_certificate_hash(candidate_id, file_hash)
        if result.get("success"):
            return jsonify(result), 200
        return jsonify(result), 500
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/blockchain/store-interview', methods=['POST'])
def store_interview():
    try:
        data = request.json
        if not data or 'candidate_id' not in data or 'evaluation_data' not in data:
            return jsonify({"success": False, "error": "JSON body requires 'candidate_id' and 'evaluation_data'"}), 400
            
        candidate_id = data['candidate_id']
        # Serialize dict to string safely for hashing
        eval_str = json.dumps(data['evaluation_data'], sort_keys=True)
        eval_hash = blockchain.get_hash(eval_str)
        
        result = blockchain.store_interview_hash(candidate_id, eval_hash)
        if result.get("success"):
            return jsonify(result), 200
        return jsonify(result), 500
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

@app.route('/api/blockchain/verify-interview', methods=['POST'])
def verify_interview():
    try:
        data = request.json
        if not data or 'candidate_id' not in data or 'evaluation_data' not in data:
            return jsonify({"success": False, "error": "JSON body requires 'candidate_id' and 'evaluation_data'"}), 400
            
        candidate_id = data['candidate_id']
        eval_str = json.dumps(data['evaluation_data'], sort_keys=True)
        eval_hash = blockchain.get_hash(eval_str)
        
        result = blockchain.verify_interview_hash(candidate_id, eval_hash)
        if result.get("success"):
            return jsonify(result), 200
        return jsonify(result), 500
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500

# ==============================================================================
# TRUSTLESS CERTIFICATE VERIFICATION WORKFLOW ENDPOINTS
# ==============================================================================

@app.route('/store-original-certificate', methods=['POST'])
def store_original_certificate():
    """
    Called by the Institution to anchor the original certificate hash.
    """
    try:
        if 'certificate' not in request.files or 'candidate_id' not in request.form:
            return jsonify({"success": False, "error": "Missing certificate file or candidate_id"}), 400
            
        file = request.files['certificate']
        candidate_id = request.form['candidate_id']
        file_bytes = file.read()
        
        file_hash = blockchain.get_hash(file_bytes)
        result = blockchain.store_certificate_hash(candidate_id, file_hash)
        
        if result.get("success"):
            return jsonify(result), 200
        return jsonify(result), 500
    except Exception as e:
        return jsonify({"success": False, "error": str(e)}), 500


@app.route('/verify-recruiter-certificate', methods=['POST'])
def verify_recruiter_certificate():
    """
    Called by the Recruiter via the UI upload form to check certificate authenticity.
    Returns Jinja rendered template with the result, NOT raw JSON.
    """
    try:
        if 'certificate' not in request.files or 'candidate_id' not in request.form:
            return render_template('resume_upload.html', verification_error="Missing certificate file or candidate_id")
            
        file = request.files['certificate']
        candidate_id = request.form['candidate_id']
        file_bytes = file.read()
        
        file_hash = blockchain.get_hash(file_bytes)
        result = blockchain.verify_certificate_hash(candidate_id, file_hash)
        
        if result.get("success"):
            is_verified = result.get("is_valid", False)
            if is_verified:
                return render_template('resume_upload.html', verification_status="VERIFIED", candidate_id=candidate_id)
            else:
                return render_template('resume_upload.html', verification_status="TAMPERED", candidate_id=candidate_id)
        else:
            return render_template('resume_upload.html', verification_error=result.get("error", "Unknown blockchain error"))
            
    except Exception as e:
        return render_template('resume_upload.html', verification_error=str(e))

@app.route('/resume-upload')
def resume_upload_page():
    return render_template('resume_upload.html')

if __name__ == "__main__":
    app.run(debug=True, host="0.0.0.0", port=5000)

# if __name__ == '__main__':
#     app.run(debug=True, port=5000)
