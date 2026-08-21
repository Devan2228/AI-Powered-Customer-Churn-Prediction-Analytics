import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns



CSV_PATH = r"E:\Data Science\AI churn project\telco_churn.csv"
sns.set_style("whitegrid") 
plt.rcParams["figure.figsize"] = (8, 5)


# 1. LOAD DATA

df = pd.read_csv(CSV_PATH) 
print("Shape:", df.shape)
print("\nColumn types:\n", df.dtypes) 
print("\nFirst 5 rows:\n", df.head())


# 2. DATA QUALITY CHECKS

print("\nMissing values per column:\n", df.isnull().sum())
print("\nDuplicate rows:", df.duplicated().sum())


# Convert TotalCharges to numeric

df["TotalCharges"] = pd.to_numeric(
    df["TotalCharges"],
    errors="coerce"
)

# Replace missing values with median

df["TotalCharges"] = df["TotalCharges"].fillna(
    df["TotalCharges"].median()
)

# 3. TARGET VARIABLE DISTRIBUTION

print("\nChurn distribution:\n", df["Churn"].value_counts(normalize=True) * 100)

plt.figure()
sns.countplot(
    data=df,
    x="Churn",
    hue="Churn",
    palette="Set2",
    legend=False
)
plt.title("Churn Distribution")
plt.savefig("eda_churn_distribution.png", bbox_inches="tight")
plt.close()

# 4. CHURN RATE BY CONTRACT TYPE

plt.figure()

churn_by_contract = (
    df.groupby("Contract")["Churn"]
    .apply(lambda x: (x == "Yes").mean() * 100)
    .sort_values(ascending=False)
)

sns.barplot(
    x=churn_by_contract.index,
    y=churn_by_contract.values,
    hue=churn_by_contract.index,
    palette="Set2",
    legend=False
)

plt.title("Churn Rate (%) by Contract Type")
plt.ylabel("Churn Rate (%)")

plt.savefig("eda_churn_by_contract.png", bbox_inches="tight")
plt.close()

print("\nChurn rate by contract:\n", churn_by_contract)


# 5. TENURE DISTRIBUTION - CHURNED VS RETAINED

plt.figure()

sns.histplot(
    data=df,
    x="tenure",
    hue="Churn",
    bins=30,
    kde=True,
    element="step"
)

plt.title("Tenure Distribution: Churned vs Retained")
plt.savefig("eda_tenure_distribution.png", bbox_inches="tight")
plt.close()


# 6. MONTHLY CHARGES - CHURNED VS RETAINED

plt.figure()

sns.boxplot(
    data=df,
    x="Churn",
    y="MonthlyCharges",
    hue="Churn",
    palette="Set2",
    legend=False
)

plt.title("Monthly Charges: Churned vs Retained")
plt.savefig("eda_monthly_charges_boxplot.png", bbox_inches="tight")
plt.close()


# 7. CHURN RATE BY INTERNET SERVICE
plt.figure()

churn_by_internet = (
    df.groupby("InternetService")["Churn"]
    .apply(lambda x: (x == "Yes").mean() * 100)
    .sort_values(ascending=False)
)

sns.barplot(
    x=churn_by_internet.index,
    y=churn_by_internet.values,
    hue=churn_by_internet.index,
    palette="Set2",
    legend=False
)

plt.title("Churn Rate (%) by Internet Service")
plt.ylabel("Churn Rate (%)")

plt.savefig("eda_churn_by_internet.png", bbox_inches="tight")
plt.close()

print("\nChurn rate by internet service:\n", churn_by_internet)\

# ---------------------------------------------------------
# 8. COMPLAINTS AND USAGE CHANGE VS CHURN
# ---------------------------------------------------------

# Complaints vs Churn
plt.figure()

sns.boxplot(
    data=df,
    x="Churn",
    y="NumComplaintsLast90Days",
    hue="Churn",
    palette="Set2",
    legend=False
)

plt.title("Complaints (last 90 days): Churned vs Retained")
plt.xlabel("Churn")
plt.ylabel("Number of Complaints (Last 90 Days)")

plt.savefig(
    "eda_complaints_boxplot.png",
    bbox_inches="tight"
)

plt.close()


# Usage Change vs Churn
plt.figure()

sns.boxplot(
    data=df,
    x="Churn",
    y="RecentUsageChangePct",
    hue="Churn",
    palette="Set2",
    legend=False
)

plt.title("Recent Usage Change (%): Churned vs Retained")
plt.xlabel("Churn")
plt.ylabel("Recent Usage Change (%)")

plt.savefig(
    "eda_usage_change_boxplot.png",
    bbox_inches="tight"
)

plt.close()


# ---------------------------------------------------------
# 9. CORRELATION HEATMAP (NUMERIC FEATURES)
# ---------------------------------------------------------

numeric_cols = [
    "tenure",
    "MonthlyCharges",
    "TotalCharges",
    "NumComplaintsLast90Days",
    "RecentUsageChangePct",
    "SeniorCitizen"
]

# Convert Churn into numerical format
# Yes = 1, No = 0
df["Churn_binary"] = (
    df["Churn"] == "Yes"
).astype(int)


# Calculate correlation
corr = df[
    numeric_cols + ["Churn_binary"]
].corr()


# Create heatmap
plt.figure(figsize=(8, 6))

sns.heatmap(
    corr,
    annot=True,
    cmap="coolwarm",
    fmt=".2f"
)

plt.title("Correlation Heatmap")

plt.savefig(
    "eda_correlation_heatmap.png",
    bbox_inches="tight"
)

plt.close()


# ---------------------------------------------------------
# 10. ENCODE CATEGORICAL VARIABLES
#     PREPARATION FOR MACHINE LEARNING
# ---------------------------------------------------------

# Create a copy so that the original df remains unchanged
df_model = df.copy()


# ---------------------------------------------------------
# Binary Yes/No columns -> 1/0
# ---------------------------------------------------------

binary_cols = [
    "Partner",
    "Dependents",
    "PhoneService",
    "PaperlessBilling",
    "Churn"
]

for col in binary_cols:
    df_model[col] = df_model[col].map({
        "Yes": 1,
        "No": 0
    })


# ---------------------------------------------------------
# Gender -> 1/0
# ---------------------------------------------------------

df_model["gender"] = df_model["gender"].map({
    "Male": 1,
    "Female": 0
})


# ---------------------------------------------------------
# Multi-category columns -> One-Hot Encoding
# ---------------------------------------------------------

categorical_cols = [
    "MultipleLines",
    "InternetService",
    "OnlineSecurity",
    "OnlineBackup",
    "DeviceProtection",
    "TechSupport",
    "StreamingTV",
    "StreamingMovies",
    "Contract",
    "PaymentMethod"
]

df_model = pd.get_dummies(
    df_model,
    columns=categorical_cols,
    drop_first=True
)


# CHECK FOR MISSING VALUES AFTER ENCODING


print("\nMissing values after encoding:")

missing_after_encoding = (
    df_model.isnull().sum()
)

print(
    missing_after_encoding[
        missing_after_encoding > 0
    ]
)



# DROP UNNECESSARY COLUMNS


# Churn_binary was created only for correlation analysis.
# customerID is an identifier and should not be used as a feature.

df_model = df_model.drop(
    columns=[
        "Churn_binary",
        "customerID"
    ]
)


# FINAL DATASET INFORMATION


print(
    "\nFinal shape ready for modeling:",
    df_model.shape
)

print(
    "\nColumns ready for modeling:\n",
    df_model.columns.tolist()
)


# 11. SAVE CLEANED / ENCODED DATASET FOR ML STEP

df_model.to_csv(
    "telco_churn_cleaned.csv",
    index=False
)

print(
    "\nSaved cleaned dataset as "
    "telco_churn_cleaned.csv"
)

print(
    "Saved chart images as "
    "eda_*.png in the current folder"
)


