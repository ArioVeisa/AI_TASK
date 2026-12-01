"""Fase 2 — Train classifier MBTI.

Input : Q1-Q60 (jawaban -1/0/1) dari dataset/mbti_major_dataset.csv
Output: model terbaik disimpan ke models/mbti_classifier.joblib
        label encoder ke models/label_encoder.joblib
        laporan evaluasi tercetak + tersimpan ke models/eval_report.txt
"""
from pathlib import Path

import joblib
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.linear_model import LogisticRegression
from sklearn.metrics import accuracy_score, classification_report
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import LabelEncoder

SEED = 42
MODEL_DIR = Path("models")

df = pd.read_csv("dataset/mbti_major_dataset.csv")
X = df[[f"Q{i}" for i in range(1, 61)]].values
y_raw = df["MBTI_Type"].values

le = LabelEncoder()
y = le.fit_transform(y_raw)

X_train, X_test, y_train, y_test = train_test_split(
    X, y, test_size=0.2, random_state=SEED, stratify=y
)

candidates = {
    "LogisticRegression": LogisticRegression(max_iter=2000, random_state=SEED),
    "RandomForest": RandomForestClassifier(n_estimators=200, random_state=SEED),
}

report_lines = [f"n_samples={len(X)}, n_classes={len(le.classes_)}\n"]
best_name, best_model, best_acc = None, None, -1.0
for name, model in candidates.items():
    model.fit(X_train, y_train)
    acc = accuracy_score(y_test, model.predict(X_test))
    report_lines.append(f"\n=== {name} — accuracy: {acc:.4f} ===\n")
    report_lines.append(classification_report(y_test, model.predict(X_test), target_names=le.classes_))
    print(f"{name}: accuracy={acc:.4f}")
    if acc > best_acc:
        best_name, best_model, best_acc = name, model, acc

report_lines.append(f"\nBEST: {best_name} (accuracy={best_acc:.4f})\n")
print(f"BEST: {best_name} (accuracy={best_acc:.4f})")

MODEL_DIR.mkdir(exist_ok=True)
joblib.dump(best_model, MODEL_DIR / "mbti_classifier.joblib")
joblib.dump(le, MODEL_DIR / "label_encoder.joblib")
(MODEL_DIR / "eval_report.txt").write_text("".join(report_lines))
print("Saved:", MODEL_DIR / "mbti_classifier.joblib")
