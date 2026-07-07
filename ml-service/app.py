from flask import Flask, request, jsonify
from flask_cors import CORS
import os
import json
import traceback

from dataset_generator import generate_balanced_dataset
from train_model import train_and_evaluate
from explanation_engine import ExplanationEngine

app = Flask(__name__)
# Enable CORS for cross-service calls
CORS(app)

# Ensure folders exist
current_dir = os.path.dirname(os.path.abspath(__file__))
os.makedirs(os.path.join(current_dir, "data"), exist_ok=True)
os.makedirs(os.path.join(current_dir, "models"), exist_ok=True)

# Initialize explanation engine
explanation_engine = ExplanationEngine()

@app.route("/predict", methods=["POST"])
def predict():
    try:
        data = request.json
        if not data:
            return jsonify({"error": "No input data provided"}), 400
            
        # Ensure all required features are present, fill with default baselines if missing
        record = {}
        for feat, baseline in explanation_engine.baselines.items():
            record[feat] = data.get(feat, baseline)
            # Ensure correct types
            if feat in ["age", "gender", "chest_pain", "difficulty_breathing", "severe_bleeding", 
                       "dizziness", "fatigue", "vomiting", "loss_of_consciousness", "seizures", 
                       "diabetes", "hypertension", "heart_disease", "asthma", "kidney_disease"]:
                record[feat] = int(record[feat])
            elif feat in ["height", "weight", "bmi", "heart_rate", "systolic_bp", "diastolic_bp", 
                         "oxygen_saturation", "respiratory_rate", "body_temperature", "pain_scale"]:
                record[feat] = float(record[feat])
                
        # Generate prediction and explanation
        result = explanation_engine.explain(record)
        return jsonify(result)
        
    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"error": str(e), "trace": traceback.format_exc()}), 500

@app.route("/train", methods=["POST"])
def train():
    try:
        # Check if dataset exists, if not generate it
        data_path = os.path.join(current_dir, "data", "triage_dataset.csv")
        if not os.path.exists(data_path):
            print("Generating new clinical dataset...")
            generate_balanced_dataset(data_path)
            
        # Trigger training and evaluation
        train_and_evaluate()
        
        # Reload explanation engine model binaries
        explanation_engine.load_model_if_needed()
        
        # Read the newly created report
        report_path = os.path.join(current_dir, "models", "evaluation_report.json")
        with open(report_path, "r") as f:
            report_data = json.load(f)
            
        return jsonify({
            "message": "Model training and evaluation successfully completed",
            "report": report_data
        })
        
    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"error": str(e), "trace": traceback.format_exc()}), 500

@app.route("/metrics", methods=["GET"])
def get_metrics():
    try:
        report_path = os.path.join(current_dir, "models", "evaluation_report.json")
        if not os.path.exists(report_path):
            # If no trained model, run training first
            print("No trained model found. Running training pipeline...")
            
            data_path = os.path.join(current_dir, "data", "triage_dataset.csv")
            if not os.path.exists(data_path):
                generate_balanced_dataset(data_path)
                
            train_and_evaluate()
            
        with open(report_path, "r") as f:
            report_data = json.load(f)
            
        return jsonify(report_data)
        
    except Exception as e:
        print(traceback.format_exc())
        return jsonify({"error": str(e), "trace": traceback.format_exc()}), 500

if __name__ == "__main__":
    # Run Flask service on Port 5000
    app.run(host="0.0.0.0", port=5000, debug=False)
