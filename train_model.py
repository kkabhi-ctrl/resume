import json
import pandas as pd
from sklearn.model_selection import train_test_split
from sklearn.ensemble import RandomForestClassifier
from sklearn.metrics import classification_report
import numpy as np
import joblib

# ---------- LOAD DATA ----------
with open("training_data.json", "r", encoding="utf-8") as f:
    data = json.load(f)

rows = []

for record in data:
    claims = record["structured_claims"]
    footprint = record["digital_footprint"]
    email = record["email"]
    label = record["ground_truth"]["fraud_label"]

    account_age = 2026 - footprint["account_created_year"]
    experience_gap = claims["claimed_years_experience"] - account_age

    skill_match = 1 if footprint["top_language"] in claims["skills"] else 0

    email_score = 3 if email["domain_type"] == "corporate" else \
                  2 if email["domain_type"] == "university" else \
                  1 if email["domain_type"] == "public" else 0

    rows.append({
        "claimed_experience": claims["claimed_years_experience"],
        "repo_count": footprint["repo_count"],
        "account_age": account_age,
        "last_commit_days": footprint["last_commit_days_ago"],
        "experience_gap": experience_gap,
        "skill_match": skill_match,
        "email_score": email_score,
        "fraud_label": label
    })

df = pd.DataFrame(rows)

# ---------- FEATURES ----------
X = df.drop(columns=["fraud_label"])
y = df["fraud_label"]

# ---------- SPLIT ----------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42
)

# ---------- TRAIN ----------
model = RandomForestClassifier(n_estimators=200, max_depth=6)
model.fit(X_train, y_train)

# ---------- EVALUATE ----------
preds = model.predict(X_test)
print(classification_report(y_test, preds))

# ---------- SAVE MODEL ----------
joblib.dump(model, "fraud_model.pkl")

print("Model saved as fraud_model.pkl")