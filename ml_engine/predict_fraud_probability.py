import joblib
import numpy as np
import datetime
import os

# Load the model from the current directory
model_path = os.path.join(os.path.dirname(__file__), "fraud_model.pkl")
model = joblib.load(model_path)

CURRENT_YEAR = datetime.datetime.now().year

def compute_features(data):
    claims = data["structured_claims"]
    footprint = data["digital_footprint"]
    email = data["email"]

    account_age = CURRENT_YEAR - footprint["account_created_year"]
    experience_gap = claims["claimed_years_experience"] - account_age

    skill_match = 1 if footprint["top_language"] in claims["skills"] else 0

    email_score = 3 if email["domain_type"] == "corporate" else \
                  2 if email["domain_type"] == "university" else \
                  1 if email["domain_type"] == "public" else 0

    return [
        claims["claimed_years_experience"],
        footprint["repo_count"],
        account_age,
        footprint["last_commit_days_ago"],
        experience_gap,
        skill_match,
        email_score
    ]

def predict_fraud_probability(data):
    features = np.array([compute_features(data)])
    # Ensure features is 2D for the model
    probability = model.predict_proba(features)[0][1]
    return round(probability * 100, 2)
