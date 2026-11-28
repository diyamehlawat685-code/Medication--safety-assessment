"""MedGuard FAERS Co-Reporting Adverse Outcome Risk Classification.

Input:  drug_pairs_processed.csv
Output: logistic_model.pkl, scaler.pkl

CLINICAL RATIONALE:
Classifies whether a drug pair presents a high serious adverse reaction proportion
(serious_ratio >= 0.50) based on pharmacovigilance co-reporting volume and marginal
drug utilization frequencies without circular target leakage.
"""

from pathlib import Path
import warnings
warnings.filterwarnings("ignore")

import joblib
import numpy as np
import pandas as pd
from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler

BASE_DIR = Path(__file__).resolve().parent
DATA_FILE = BASE_DIR / "drug_pairs_processed.csv"

def main():
    if not DATA_FILE.exists():
        raise FileNotFoundError(f"File not found: {DATA_FILE}")

    df = pd.read_csv(DATA_FILE)
    required = ["drug1", "drug2", "report_count", "serious_count", "serious_ratio"]
    df = df.dropna(subset=required).copy()
    df["report_count"] = pd.to_numeric(df["report_count"], errors="coerce")
    df["serious_ratio"] = pd.to_numeric(df["serious_ratio"], errors="coerce")
    df = df.dropna(subset=["report_count", "serious_ratio"])
    df = df[(df["report_count"] > 0) & (df["serious_ratio"].between(0, 1))].copy()

    # Deduplicate unordered pairs
    df["pair_key"] = df.apply(
        lambda r: tuple(sorted([str(r["drug1"]).strip().lower(), str(r["drug2"]).strip().lower()])),
        axis=1
    )
    df = df.drop_duplicates("pair_key").copy()

    # Feature Engineering (drug frequencies and log-volume without direct target leakage)
    d1_counts = df["drug1"].value_counts()
    d2_counts = df["drug2"].value_counts()
    d_total = d1_counts.add(d2_counts, fill_value=0)
    df["d1_freq"] = df["drug1"].map(d_total).fillna(1)
    df["d2_freq"] = df["drug2"].map(d_total).fillna(1)
    df["max_freq"] = np.log1p(np.maximum(df["d1_freq"], df["d2_freq"]))
    df["min_freq"] = np.log1p(np.minimum(df["d1_freq"], df["d2_freq"]))
    df["log_reports"] = np.log1p(df["report_count"])

    # Target: High Serious Reaction Proportion (serious_ratio >= 0.50)
    df["high_serious_risk"] = (df["serious_ratio"] >= 0.50).astype(int)

    features = ["log_reports", "max_freq", "min_freq"]
    X = df[features]
    y = df["high_serious_risk"]

    X_train, X_test, y_train, y_test = train_test_split(
        X, y, test_size=0.30, random_state=42, stratify=y
    )

    scaler = StandardScaler()
    X_train_sc = scaler.fit_transform(X_train)
    X_test_sc = scaler.transform(X_test)

    # Primary Model: Logistic Regression
    lr = LogisticRegression(solver="liblinear", C=1.0, random_state=42)
    lr.fit(X_train_sc, y_train)
    pred_lr = lr.predict(X_test_sc)
    acc_lr = accuracy_score(y_test, pred_lr)

    # Comparison Model: Decision Tree
    dt = DecisionTreeClassifier(max_depth=4, random_state=42)
    dt.fit(X_train, y_train)
    pred_dt = dt.predict(X_test)
    acc_dt = accuracy_score(y_test, pred_dt)

    print("=" * 65)
    print("FAERS CO-REPORTING ADVERSE OUTCOME RISK MODEL")
    print("=" * 65)
    print(f"Total Unique Pairs: {len(df):,}")
    print(f"Train Partition:    {len(X_train):,}")
    print(f"Test Partition:     {len(X_test):,}")
    print("-" * 65)
    print(f"Logistic Regression Accuracy: {acc_lr * 100:.2f}%")
    print(f"Decision Tree Accuracy:       {acc_dt * 100:.2f}%")
    print("-" * 65)
    print("\nClassification Report (Logistic Regression):")
    print(classification_report(y_test, pred_lr, digits=4))

    # Save models
    joblib.dump(lr, BASE_DIR / "logistic_model.pkl")
    joblib.dump(scaler, BASE_DIR / "scaler.pkl")
    print(f"Saved: {BASE_DIR / 'logistic_model.pkl'}")
    print(f"Saved: {BASE_DIR / 'scaler.pkl'}")
    print("=" * 65)

if __name__ == "__main__":
    main()
