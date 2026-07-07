import pandas as pd
import numpy as np
import os
import json
import joblib
from sklearn.model_selection import train_test_split
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import accuracy_score, precision_recall_fscore_support, roc_auc_score, confusion_matrix

# Try importing advanced gradient boosters with fallback to sklearn versions
try:
    from xgboost import XGBClassifier
    XGB_AVAILABLE = True
except ImportError:
    from sklearn.ensemble import GradientBoostingClassifier as XGBClassifier
    XGB_AVAILABLE = False

try:
    from lightgbm import LGBMClassifier
    LGBM_AVAILABLE = True
except ImportError:
    from sklearn.ensemble import HistGradientBoostingClassifier as LGBMClassifier
    LGBM_AVAILABLE = False

from sklearn.linear_model import LogisticRegression
from sklearn.tree import DecisionTreeClassifier
from sklearn.ensemble import RandomForestClassifier

def train_and_evaluate():
    current_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(current_dir, "data", "triage_dataset.csv")
    
    if not os.path.exists(data_path):
        raise FileNotFoundError(f"Triage dataset not found at {data_path}. Please run dataset_generator.py first.")
        
    df = pd.read_csv(data_path)
    
    # Feature columns
    numerical_features = [
        "age", "height", "weight", "bmi", "heart_rate", "systolic_bp", 
        "diastolic_bp", "oxygen_saturation", "respiratory_rate", 
        "body_temperature", "pain_scale"
    ]
    binary_features = [
        "gender", "chest_pain", "difficulty_breathing", "severe_bleeding", 
        "dizziness", "fatigue", "vomiting", "loss_of_consciousness", 
        "seizures", "diabetes", "hypertension", "heart_disease", 
        "asthma", "kidney_disease"
    ]
    
    feature_cols = numerical_features + binary_features
    X = df[feature_cols]
    
    # Encode target
    category_mapping = {
        "Dischargeable": 0,
        "Low Risk": 1,
        "Moderate Risk": 2,
        "High Risk": 3,
        "Critical": 4
    }
    y = df["risk_category"].map(category_mapping)
    
    # Split
    X_train, X_test, y_train, y_test = train_test_split(X, y, test_size=0.2, random_state=42, stratify=y)
    
    # Fit Scaler
    scaler = StandardScaler()
    
    # We only scale the numerical features. Standard practice is to not scale binary indicators,
    # but scaling everything together is also fine. Let's fit the scaler on the full features,
    # or just scale the numerical ones. Scaling everything is safer for linear models.
    # Let's scale X_train and X_test.
    X_train_scaled = scaler.fit_transform(X_train)
    X_test_scaled = scaler.transform(X_test)
    
    # Save the scaler
    scaler_path = os.path.join(current_dir, "models", "scaler.pkl")
    os.makedirs(os.path.dirname(scaler_path), exist_ok=True)
    joblib.dump(scaler, scaler_path)
    
    # Define models
    models = {
        "Logistic Regression": LogisticRegression(max_iter=1000, random_state=42),
        "Decision Tree": DecisionTreeClassifier(max_depth=6, random_state=42),
        "Random Forest": RandomForestClassifier(n_estimators=100, max_depth=10, random_state=42),
    }
    
    if XGB_AVAILABLE:
        models["XGBoost"] = XGBClassifier(eval_metric='mlogloss', random_state=42)
    else:
        models["XGBoost (Fallback)"] = XGBClassifier(n_estimators=100, random_state=42)
        
    if LGBM_AVAILABLE:
        models["LightGBM"] = LGBMClassifier(random_state=42, verbose=-1)
    else:
        models["LightGBM (Fallback)"] = LGBMClassifier(max_iter=100, random_state=42)
        
    # Evaluate each
    results = {}
    best_f1 = 0
    best_model_name = None
    best_model_obj = None
    
    for name, model in models.items():
        print(f"Training {name}...")
        model.fit(X_train_scaled, y_train)
        
        preds = model.predict(X_test_scaled)
        probs = model.predict_proba(X_test_scaled)
        
        acc = accuracy_score(y_test, preds)
        precision, recall, f1, _ = precision_recall_fscore_support(y_test, preds, average='weighted')
        
        # Multiclass ROC-AUC (One-vs-Rest)
        try:
            auc = roc_auc_score(y_test, probs, multi_class='ovr')
        except Exception:
            auc = 0.5
            
        cm = confusion_matrix(y_test, preds)
        
        results[name] = {
            "accuracy": float(acc),
            "precision": float(precision),
            "recall": float(recall),
            "f1_score": float(f1),
            "roc_auc": float(auc),
            "confusion_matrix": cm.tolist()
        }
        
        # Select best model based on weighted F1 score
        if f1 > best_f1:
            best_f1 = f1
            best_model_name = name
            best_model_obj = model
            
    print(f"\nBest performing model: {best_model_name} with F1-Score of {best_f1:.4f}")
    
    # Save best model
    best_model_path = os.path.join(current_dir, "models", "best_model.pkl")
    joblib.dump(best_model_obj, best_model_path)
    
    # Create evaluation report JSON
    report = {
        "best_model_name": best_model_name,
        "is_real_xgboost": XGB_AVAILABLE,
        "is_real_lightgbm": LGBM_AVAILABLE,
        "models_evaluation": results,
        "feature_importance": {}
    }
    
    # Feature Importances for the best model (if applicable)
    if hasattr(best_model_obj, "feature_importances_"):
        importances = best_model_obj.feature_importances_
        feature_imp_dict = {col: float(imp) for col, imp in zip(feature_cols, importances)}
        # Sort feature importances
        sorted_imp = dict(sorted(feature_imp_dict.items(), key=lambda item: item[1], reverse=True))
        report["feature_importance"] = sorted_imp
    elif hasattr(best_model_obj, "coef_"):
        # For Logistic Regression, use average absolute coefficients
        coefs = np.abs(best_model_obj.coef_).mean(axis=0)
        feature_imp_dict = {col: float(c) for col, c in zip(feature_cols, coefs)}
        sorted_imp = dict(sorted(feature_imp_dict.items(), key=lambda item: item[1], reverse=True))
        report["feature_importance"] = sorted_imp
        
    # Save the report
    report_path = os.path.join(current_dir, "models", "evaluation_report.json")
    with open(report_path, "w") as f:
        json.dump(report, f, indent=4)
        
    print(f"Model training complete. Evaluation report saved to {report_path}")

if __name__ == "__main__":
    train_and_evaluate()
