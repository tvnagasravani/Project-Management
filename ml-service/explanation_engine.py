import numpy as np
import pandas as pd
import os
import joblib

# Try importing shap, otherwise print message
try:
    import shap
    SHAP_AVAILABLE = True
except ImportError:
    SHAP_AVAILABLE = False

class ExplanationEngine:
    def __init__(self):
        current_dir = os.path.dirname(os.path.abspath(__file__))
        self.model_path = os.path.join(current_dir, "models", "best_model.pkl")
        self.scaler_path = os.path.join(current_dir, "models", "scaler.pkl")
        
        self.model = None
        self.scaler = None
        
        if os.path.exists(self.model_path) and os.path.exists(self.scaler_path):
            self.model = joblib.load(self.model_path)
            self.scaler = joblib.load(self.scaler_path)
            
        self.feature_names = [
            "age", "height", "weight", "bmi", "heart_rate", "systolic_bp", 
            "diastolic_bp", "oxygen_saturation", "respiratory_rate", 
            "body_temperature", "pain_scale", "gender", "chest_pain", 
            "difficulty_breathing", "severe_bleeding", "dizziness", 
            "fatigue", "vomiting", "loss_of_consciousness", "seizures", 
            "diabetes", "hypertension", "heart_disease", "asthma", "kidney_disease"
        ]
        
        # Clinical baselines for local perturbation explanations
        self.baselines = {
            "age": 35.0,
            "height": 170.0,
            "weight": 70.0,
            "bmi": 24.0,
            "heart_rate": 72.0,
            "systolic_bp": 120.0,
            "diastolic_bp": 80.0,
            "oxygen_saturation": 98.0,
            "respiratory_rate": 15.0,
            "body_temperature": 98.6,
            "pain_scale": 1.0,
            "gender": 0,
            "chest_pain": 0,
            "difficulty_breathing": 0,
            "severe_bleeding": 0,
            "dizziness": 0,
            "fatigue": 0,
            "vomiting": 0,
            "loss_of_consciousness": 0,
            "seizures": 0,
            "diabetes": 0,
            "hypertension": 0,
            "heart_disease": 0,
            "asthma": 0,
            "kidney_disease": 0
        }

    def load_model_if_needed(self):
        if self.model is None or self.scaler is None:
            if os.path.exists(self.model_path) and os.path.exists(self.scaler_path):
                self.model = joblib.load(self.model_path)
                self.scaler = joblib.load(self.scaler_path)
            else:
                raise FileNotFoundError("Trained model or scaler not found. Please train the model first.")

    def explain(self, patient_dict):
        """
        Generates prediction, risk score, and detailed explainable AI metrics.
        Returns:
            {
                "risk_category": str,
                "risk_score": int (0-100),
                "reasons": [{"feature": str, "value": str, "impact": str}],
                "contributions": [{"feature": str, "weight": int}]
            }
        """
        self.load_model_if_needed()
        
        # Format input record
        input_df = pd.DataFrame([patient_dict])[self.feature_names]
        scaled_input = self.scaler.transform(input_df)
        
        # Get predictions
        predicted_class_idx = int(self.model.predict(scaled_input)[0])
        probabilities = self.model.predict_proba(scaled_input)[0]  # Array of 5 probabilities
        
        # Map class index to category string
        categories = ["Dischargeable", "Low Risk", "Moderate Risk", "High Risk", "Critical"]
        predicted_category = categories[predicted_class_idx]
        
        # Calculate Risk Score (0-100) based on weighted average of probabilities
        # Dischargeable: 0-20 (center 10)
        # Low: 21-40 (center 30)
        # Moderate: 41-60 (center 50)
        # High: 61-80 (center 70)
        # Critical: 81-100 (center 90)
        centers = np.array([10.0, 30.0, 50.0, 70.0, 90.0])
        weighted_score = float(np.dot(probabilities, centers))
        
        # Align score to the predicted category bounds to ensure consistency
        base_min = predicted_class_idx * 20
        base_max = base_min + 20
        
        # Smooth mapping within predicted category boundaries
        risk_score = base_min + int((weighted_score - 10) / 80.0 * 20.0)
        # Let's verify bounds
        risk_score = min(base_max, max(base_min, risk_score))
        if predicted_class_idx == 4 and risk_score < 81:
            risk_score = 85
        if predicted_class_idx == 0 and risk_score > 20:
            risk_score = 15
        if predicted_class_idx != 4 and risk_score == 100:
            risk_score = 79
            
        # --- EXPLAINABLE AI ---
        contributions = []
        reasons = []
        
        # Check if SHAP can be used
        use_shap = SHAP_AVAILABLE
        
        if use_shap:
            try:
                # We initialize a TreeExplainer for tree models, or KernelExplainer otherwise
                # To be absolutely safe, let's create a local explainer. If SHAP has issues,
                # the except block will catch it and fall back.
                # Since SHAP can sometimes be slow or throw errors with multi-class output in some configurations,
                # let's write a fallback right away inside the try-except.
                explainer = shap.TreeExplainer(self.model)
                shap_vals = explainer.shap_values(scaled_input)
                
                # For multiclass, shap_values is a list of arrays (one per class).
                # We are interested in the SHAP values for the predicted class, or the difference from base.
                if isinstance(shap_vals, list):
                    class_shap = shap_vals[predicted_class_idx][0]
                else:
                    # For older SHAP versions or other models
                    if len(shap_vals.shape) == 3:  # (samples, features, classes)
                        class_shap = shap_vals[0, :, predicted_class_idx]
                    else:
                        class_shap = shap_vals[0]
                
                # Zip feature names and their shap values
                raw_contributions = dict(zip(self.feature_names, class_shap))
                
            except Exception as e:
                print(f"SHAP explainer encountered error: {e}. Falling back to clinical perturbation explainer.")
                use_shap = False
                
        if not use_shap:
            # CLINICAL PERTURBATION EXPLAINER (Highly stable, mathematically sound local explainer)
            # We measure the change in the probability of High Risk + Critical classes,
            # or the predicted class probability, when resetting a feature to its normal baseline.
            raw_contributions = {}
            
            # Predict baseline probability for classes 2, 3, and 4 (Moderate, High, Critical)
            # reflecting the total "risk" probability
            def get_risk_prob(data_df):
                scaled = self.scaler.transform(data_df)
                probs = self.model.predict_proba(scaled)[0]
                # Weighted risk probability
                return float(np.dot(probs, [0.0, 0.15, 0.4, 0.75, 1.0]))
                
            current_risk = get_risk_prob(input_df)
            
            for feat in self.feature_names:
                val = patient_dict[feat]
                baseline = self.baselines[feat]
                
                if val == baseline:
                    # No deviation, no impact
                    raw_contributions[feat] = 0.0
                else:
                    # Perturb feature to its normal baseline
                    perturbed_df = input_df.copy()
                    perturbed_df.at[0, feat] = baseline
                    perturbed_risk = get_risk_prob(perturbed_df)
                    
                    # Contribution is the difference in risk caused by this feature's deviation from normal
                    # If patient has low SpO2 (e.g. 80%), resetting it to 98% will reduce risk significantly,
                    # so current_risk - perturbed_risk > 0 (positive driver of risk)
                    impact = current_risk - perturbed_risk
                    raw_contributions[feat] = impact

        # Convert raw contributions into percentages
        # Sum of absolute contributions to find total explanation weight
        abs_weights = {feat: abs(val) for feat, val in raw_contributions.items()}
        total_weight = sum(abs_weights.values())
        
        if total_weight == 0:
            # Equal weights if everything is baseline
            contributions = [{"feature": feat, "weight": int(100 / len(self.feature_names))} for feat in self.feature_names]
        else:
            # Normalize to sum to 100%
            contrib_list = []
            for feat, val in raw_contributions.items():
                pct = int(round((abs(val) / total_weight) * 100))
                # Only include features that contributed > 1%
                if pct > 0:
                    # Check direction (positive drives risk up, negative drives risk down)
                    direction = "positive" if val >= 0 else "negative"
                    contrib_list.append({
                        "feature": feat,
                        "weight": pct,
                        "direction": direction
                    })
            # Sort by weight descending
            contributions = sorted(contrib_list, key=lambda x: x["weight"], reverse=True)
            
        # Ensure percentages sum to exactly 100% by adjusting the first element
        total_pct = sum([c["weight"] for c in contributions])
        if total_pct != 100 and len(contributions) > 0:
            diff = 100 - total_pct
            contributions[0]["weight"] = max(0, contributions[0]["weight"] + diff)

        # Generate Human-Friendly Reasons and Clinical Warnings
        # Focus on abnormal vitals or positive symptoms
        def format_feat_name(name):
            return name.replace("_", " ").title().replace("Bp", "BP")
            
        # Map values to clinical strings
        for feat in self.feature_names:
            val = patient_dict[feat]
            baseline = self.baselines[feat]
            
            # Check if this feature is significantly abnormal
            is_abnormal = False
            clinical_val_str = ""
            impact_desc = "drives risk up"
            
            if feat == "oxygen_saturation" and val < 95:
                is_abnormal = True
                clinical_val_str = f"{val}% (hypoxia)"
            elif feat == "heart_rate" and (val > 100 or val < 50):
                is_abnormal = True
                clinical_val_str = f"{val} BPM (tachycardia)" if val > 100 else f"{val} BPM (bradycardia)"
            elif feat == "systolic_bp" and (val > 140 or val < 90):
                is_abnormal = True
                clinical_val_str = f"{val} mmHg (hypertension)" if val > 140 else f"{val} mmHg (hypotension)"
            elif feat == "body_temperature" and (val > 100.4 or val < 96.0):
                is_abnormal = True
                clinical_val_str = f"{val}°F (fever)" if val > 100.4 else f"{val}°F (hypothermia)"
            elif feat == "respiratory_rate" and (val > 20 or val < 10):
                is_abnormal = True
                clinical_val_str = f"{val}/min (tachypnea)" if val > 20 else f"{val}/min (bradypnea)"
            elif feat == "pain_scale" and val >= 6:
                is_abnormal = True
                clinical_val_str = f"{int(val)}/10 (severe pain)"
            elif val == 1 and feat in ["chest_pain", "difficulty_breathing", "severe_bleeding", "loss_of_consciousness", "seizures"]:
                is_abnormal = True
                clinical_val_str = "Present"
                
            # If the feature has positive contribution and is abnormal, add as key reason!
            feat_weight = next((c["weight"] for c in contributions if c["feature"] == feat), 0)
            if (is_abnormal and feat_weight > 0) or (feat_weight > 10 and is_abnormal):
                reasons.append({
                    "feature": format_feat_name(feat),
                    "value": clinical_val_str if clinical_val_str else str(val),
                    "weight": feat_weight
                })
                
        # Sort reasons by weight
        reasons = sorted(reasons, key=lambda x: x["weight"], reverse=True)[:5]
        
        # If no abnormal reasons were captured, pick the top contributing features
        if len(reasons) == 0:
            for c in contributions[:3]:
                feat = c["feature"]
                val = patient_dict[feat]
                reasons.append({
                    "feature": format_feat_name(feat),
                    "value": f"Present (1)" if val == 1 and feat in self.baselines and self.baselines[feat] == 0 else str(val),
                    "weight": c["weight"]
                })
                
        # Clean up contributions for JSON response: map technical feature names to beautiful display names
        display_contributions = []
        for c in contributions:
            display_contributions.append({
                "feature": format_feat_name(c["feature"]),
                "weight": c["weight"],
                "direction": c["direction"]
            })
            
        return {
            "risk_category": predicted_category,
            "risk_score": risk_score,
            "reasons": reasons,
            "contributions": display_contributions
        }

if __name__ == "__main__":
    # Test record
    test_patient = {
        "age": 68,
        "gender": 1,
        "height": 172.0,
        "weight": 85.0,
        "bmi": 28.7,
        "heart_rate": 115,
        "systolic_bp": 145,
        "diastolic_bp": 92,
        "oxygen_saturation": 91,
        "respiratory_rate": 24,
        "body_temperature": 101.5,
        "chest_pain": 1,
        "difficulty_breathing": 1,
        "severe_bleeding": 0,
        "dizziness": 1,
        "fatigue": 1,
        "vomiting": 0,
        "loss_of_consciousness": 0,
        "seizures": 0,
        "diabetes": 1,
        "hypertension": 1,
        "heart_disease": 1,
        "asthma": 0,
        "kidney_disease": 0,
        "pain_scale": 7
    }
    
    # Try importing model to see if it trains
    try:
        engine = ExplanationEngine()
        res = engine.explain(test_patient)
        print("Test prediction completed successfully!")
        print(res)
    except Exception as e:
        print(f"Engine test deferred (model probably not trained yet): {e}")
