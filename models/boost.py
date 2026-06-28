import pandas as pd
from xgboost import XGBClassifier
from sklearn.metrics import (
    accuracy_score,
    precision_score,
    recall_score,
    f1_score,
    confusion_matrix,
    classification_report
)

import joblib

# =====================
# LOAD TRAIN FILES
# =====================

benign_train = pd.read_csv(r"D:\intienrship\ble model\nospam_12hr.csv")
attack_train1 = pd.read_csv(r"D:\intienrship\ble model\spam1_6hr.csv")
attack_train2 = pd.read_csv(r"D:\intienrship\ble model\attacker_1hr_100ms_1.csv")

benign_train["label"] = 0
attack_train1["label"] = 1
attack_train2["label"] = 1

train_df = pd.concat(
    [benign_train, attack_train1, attack_train2],
    ignore_index=True
)

# =====================
# LOAD TEST FILES
# =====================

benign_test = pd.read_csv(r"D:\intienrship\ble model\baseline_noattacker.csv")
attack_test1 = pd.read_csv(r"D:\intienrship\ble model\spam2_6hr.csv")
attack_test2 = pd.read_csv(r"D:\intienrship\ble model\attacker_1hr_100ms_2.csv")
attack_test3 = pd.read_csv(r"D:\intienrship\ble model\attacker_1hr_20ms.csv")

benign_test["label"] = 0
attack_test1["label"] = 1
attack_test2["label"] = 1
attack_test3["label"] = 1

test_df = pd.concat(
    [benign_test, attack_test1, attack_test2, attack_test3],
    ignore_index=True
)

# =====================
# FEATURES / LABELS
# =====================

X_train = train_df.drop("label", axis=1)
y_train = train_df["label"]

X_test = test_df.drop("label", axis=1)
y_test = test_df["label"]

# Handle NaNs
X_train = X_train.fillna(0)
X_test = X_test.fillna(0)

# =====================
# XGBOOST
# =====================

model = XGBClassifier(
    n_estimators=300,
    max_depth=6,
    learning_rate=0.05,
    subsample=0.8,
    colsample_bytree=0.8,
    objective="binary:logistic",
    eval_metric="logloss",
    random_state=42
)

model.fit(X_train, y_train)

# =====================
# PREDICTION
# =====================

y_pred = model.predict(X_test)

# =====================
# EVALUATION
# =====================

print("Accuracy :", accuracy_score(y_test, y_pred))
print("Precision:", precision_score(y_test, y_pred))
print("Recall   :", recall_score(y_test, y_pred))
print("F1 Score :", f1_score(y_test, y_pred))

print("\nConfusion Matrix")
print(confusion_matrix(y_test, y_pred))

print("\nClassification Report")
print(classification_report(y_test, y_pred))



