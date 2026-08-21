import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import seaborn as sns

from sklearn.model_selection import train_test_split
from sklearn.linear_model import LogisticRegression
from sklearn.ensemble import RandomForestClassifier
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, f1_score,
    roc_auc_score, confusion_matrix, classification_report, RocCurveDisplay
)

# ---------------------------------------------------------
# 0. SETTINGS
# ---------------------------------------------------------
CSV_PATH = r"E:\Data Science Besant\AI CHURN\telco_churn_cleaned.csv"
RAW_CSV_PATH = r"E:\Data Science Besant\AI CHURN\telco_churn.csv"   # original file, has customerID
OUTPUT_PATH = r"E:\Data Science Besant\AI CHURN\churn_predictions_for_powerbi.csv"
sns.set_style("whitegrid")

# ---------------------------------------------------------
# 1. LOAD CLEANED DATA (for training - no customerID, all encoded)
# ---------------------------------------------------------
df = pd.read_csv(CSV_PATH)
print("Shape:", df.shape)

X = df.drop(columns=["Churn"])
y = df["Churn"]

print("\nChurn rate in dataset:", round(y.mean() * 100, 1), "%")

# ---------------------------------------------------------
# 2. TRAIN / TEST SPLIT
# ---------------------------------------------------------
X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=42, stratify=y
)
print("Train size:", X_train.shape, " Test size:", X_test.shape)

# ---------------------------------------------------------
# 3. SCALE FEATURES (helps Logistic Regression converge well)
# ---------------------------------------------------------
scaler = StandardScaler()
X_train_scaled = scaler.fit_transform(X_train)
X_test_scaled = scaler.transform(X_test)

# ---------------------------------------------------------
# 4. MODEL 1: LOGISTIC REGRESSION (baseline)
# ---------------------------------------------------------
log_model = LogisticRegression(max_iter=1000, random_state=42)
log_model.fit(X_train_scaled, y_train)
log_preds = log_model.predict(X_test_scaled)
log_probs = log_model.predict_proba(X_test_scaled)[:, 1]

# ---------------------------------------------------------
# 5. MODEL 2: RANDOM FOREST (stronger, no scaling needed)
# ---------------------------------------------------------
rf_model = RandomForestClassifier(
    n_estimators=300, max_depth=8, random_state=42, class_weight="balanced"
)
rf_model.fit(X_train, y_train)
rf_preds = rf_model.predict(X_test)
rf_probs = rf_model.predict_proba(X_test)[:, 1]

# ---------------------------------------------------------
# 6. EVALUATE BOTH MODELS
# ---------------------------------------------------------
def evaluate(name, y_true, preds, probs):
    print(f"\n--- {name} ---")
    print("Accuracy:", round(accuracy_score(y_true, preds), 3))
    print("Precision:", round(precision_score(y_true, preds), 3))
    print("Recall:", round(recall_score(y_true, preds), 3))
    print("F1 Score:", round(f1_score(y_true, preds), 3))
    print("ROC-AUC:", round(roc_auc_score(y_true, probs), 3))
    print("\nConfusion Matrix:\n", confusion_matrix(y_true, preds))
    print("\nClassification Report:\n", classification_report(y_true, preds))

evaluate("Logistic Regression", y_test, log_preds, log_probs)
evaluate("Random Forest", y_test, rf_preds, rf_probs)

# ROC curve comparison
plt.figure()
RocCurveDisplay.from_predictions(y_test, log_probs, name="Logistic Regression")
RocCurveDisplay.from_predictions(y_test, rf_probs, name="Random Forest", ax=plt.gca())
plt.title("ROC Curve Comparison")
plt.savefig("ml_roc_curve.png", bbox_inches="tight")
plt.close()

# ---------------------------------------------------------
# 7. FEATURE IMPORTANCE (Random Forest) - "why" customers churn
# ---------------------------------------------------------
importances = pd.Series(rf_model.feature_importances_, index=X.columns)
importances = importances.sort_values(ascending=False).head(15)

plt.figure(figsize=(8, 6))
sns.barplot(x=importances.values, y=importances.index, hue=importances.index,
            palette="Set2", legend=False)
plt.title("Top 15 Features Driving Churn (Random Forest)")
plt.xlabel("Importance")
plt.savefig("ml_feature_importance.png", bbox_inches="tight")
plt.close()

print("\nTop churn drivers:\n", importances)

# ---------------------------------------------------------
# 8. GENERATE CHURN PROBABILITY FOR EVERY CUSTOMER
# ---------------------------------------------------------
all_probs = rf_model.predict_proba(X)[:, 1]

df["ChurnProbability"] = (all_probs * 100).round(1)

df["RiskSegment"] = pd.cut(
    df["ChurnProbability"],
    bins=[-1, 30, 60, 100],
    labels=["Low Risk", "Medium Risk", "High Risk"]
)

print("\nRisk segment counts:\n", df["RiskSegment"].value_counts())

# ---------------------------------------------------------
# 9. REATTACH customerID FROM THE ORIGINAL RAW FILE
# ---------------------------------------------------------
# telco_churn_cleaned.csv never had customerID (it was dropped on purpose
# before training, since an ID shouldn't be used as a predictive feature).
# We reload the ORIGINAL file here just to grab the ID column, then attach
# it back by row position. This only works because eda_churn.py never
# reordered, filtered, or dropped rows - row 0 in the raw file still
# corresponds to row 0 in the cleaned file, and so on.

raw = pd.read_csv(RAW_CSV_PATH)

assert len(raw) == len(df), (
    "Row counts don't match between telco_churn.csv and "
    "telco_churn_cleaned.csv - customerID cannot be safely reattached. "
    "Re-run eda_churn.py to regenerate a matching cleaned file."
)

df.insert(0, "customerID", raw["customerID"].values)

# ---------------------------------------------------------
# 10. SAVE FINAL OUTPUT FOR POWER BI
# ---------------------------------------------------------
priority_cols = [
    "customerID", "tenure", "MonthlyCharges", "TotalCharges",
    "NumComplaintsLast90Days", "RecentUsageChangePct", "Churn",
    "ChurnProbability", "RiskSegment"
]
priority_cols = [c for c in priority_cols if c in df.columns]
remaining_cols = [c for c in df.columns if c not in priority_cols]
final_output_cols = priority_cols + remaining_cols

df[final_output_cols].to_csv(OUTPUT_PATH, index=False)

print(f"\nSaved churn_predictions_for_powerbi.csv to {OUTPUT_PATH}")
print("First columns:", df[final_output_cols].columns[:5].tolist())
print("Saved chart images: ml_roc_curve.png, ml_feature_importance.png")

# ---------------------------------------------------------
# 11. TOP 10 HIGHEST-RISK CUSTOMERS
# ---------------------------------------------------------
top_risk = df.sort_values("ChurnProbability", ascending=False).head(10)
print(
    "\nTop 10 highest-risk customers:\n",
    top_risk[["customerID", "ChurnProbability",
              "NumComplaintsLast90Days", "RecentUsageChangePct"]]
)