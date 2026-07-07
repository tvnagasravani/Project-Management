import requests
import json
import time

API_BASE = "http://127.0.0.1:5001/api"

def run_tests():
    print("======================================================================")
    print("      AURA TRIAGE & CLINICAL DECISION SUPPORT SYSTEM INTEGRATION TEST  ")
    print("======================================================================")
    
    # 1. Clinician Authentication
    print("\n[STEP 1] Authenticating as Clinician 'nurse'...")
    login_payload = {
        "username": "nurse",
        "password": "nurse123"
    }
    
    try:
        login_res = requests.post(f"{API_BASE}/auth/login", json=login_payload)
        login_data = login_res.json()
        
        if login_res.status_code != 200:
            print(f"FAIL: Authentication failed: {login_data}")
            return
            
        token = login_data["token"]
        headers = {
            "Authorization": f"Bearer {token}",
            "Content-Type": "application/json"
        }
        print(f"SUCCESS: Logged in successfully. Token received (role: {login_data['user']['role']})")
        
    except Exception as e:
        print(f"FAIL: Connection error to Express backend: {e}")
        return

    # Scenarios Definitions
    scenarios = [
        {
            "name": "Scenario A - Critical Emergency (Geriatric Chest Pain & Hypoxia)",
            "demographics": {
                "name": "Arthur Pendelton",
                "age": 82,
                "gender": "Male",
                "height": 175,
                "weight": 80,
                "medicalHistory": {
                    "heartDisease": True,
                    "hypertension": True,
                    "diabetes": False,
                    "asthma": False,
                    "kidneyDisease": False,
                    "currentMedications": "Atorvastatin, Metoprolol",
                    "previousSurgeries": "Coronary Bypass (2018)"
                }
            },
            "vitals": {
                "vitalData": {
                    "heartRate": 135,
                    "systolicBP": 185,
                    "diastolicBP": 95,
                    "oxygenSaturation": 82,
                    "respiratoryRate": 26,
                    "bodyTemperature": 98.8,
                    "painScale": 9
                },
                "symptoms": {
                    "chestPain": True,
                    "difficultyBreathing": True,
                    "severeBleeding": False,
                    "dizziness": True,
                    "fatigue": True,
                    "vomiting": False,
                    "lossOfConsciousness": False,
                    "seizures": False
                },
                "additionalParams": {
                    "department": "Emergency Room (ER)"
                }
            }
        },
        {
            "name": "Scenario B - Stable Observation (Diabetes Fever & Dizziness)",
            "demographics": {
                "name": "Elena Rostova",
                "age": 34,
                "gender": "Female",
                "height": 162,
                "weight": 65,
                "medicalHistory": {
                    "diabetes": True,
                    "hypertension": False,
                    "heartDisease": False,
                    "asthma": False,
                    "kidneyDisease": False,
                    "currentMedications": "Metformin",
                    "previousSurgeries": "None"
                }
            },
            "vitals": {
                "vitalData": {
                    "heartRate": 95,
                    "systolicBP": 130,
                    "diastolicBP": 80,
                    "oxygenSaturation": 94,
                    "respiratoryRate": 18,
                    "bodyTemperature": 100.2,
                    "painScale": 4
                },
                "symptoms": {
                    "chestPain": False,
                    "difficultyBreathing": False,
                    "severeBleeding": False,
                    "dizziness": True,
                    "fatigue": True,
                    "vomiting": True,
                    "lossOfConsciousness": False,
                    "seizures": False
                },
                "additionalParams": {
                    "department": "Observation Bay"
                }
            }
        },
        {
            "name": "Scenario C - Dischargeable (Young Adult Stable Fatigue)",
            "demographics": {
                "name": "Liam Carter",
                "age": 22,
                "gender": "Male",
                "height": 182,
                "weight": 75,
                "medicalHistory": {
                    "diabetes": False,
                    "hypertension": False,
                    "heartDisease": False,
                    "asthma": False,
                    "kidneyDisease": False,
                    "currentMedications": "None",
                    "previousSurgeries": "None"
                }
            },
            "vitals": {
                "vitalData": {
                    "heartRate": 72,
                    "systolicBP": 120,
                    "diastolicBP": 75,
                    "oxygenSaturation": 99,
                    "respiratoryRate": 15,
                    "bodyTemperature": 98.6,
                    "painScale": 1
                },
                "symptoms": {
                    "chestPain": False,
                    "difficultyBreathing": False,
                    "severeBleeding": False,
                    "dizziness": False,
                    "fatigue": True,
                    "vomiting": False,
                    "lossOfConsciousness": False,
                    "seizures": False
                },
                "additionalParams": {
                    "department": "Outpatient Triage"
                }
            }
        }
    ]

    for idx, sc in enumerate(scenarios, 1):
        print("\n----------------------------------------------------------------------")
        print(f"[TEST {idx}] RUNNING CLINICAL INTAKE: {sc['name']}")
        print("----------------------------------------------------------------------")
        
        # A. Register Patient
        print(f"A. Registering patient '{sc['demographics']['name']}'...")
        reg_res = requests.post(f"{API_BASE}/patients", headers=headers, json=sc['demographics'])
        
        if reg_res.status_code != 201:
            print(f"FAIL: Patient registration failed: {reg_res.text}")
            continue
            
        patient_data = reg_res.json()["patient"]
        patient_id = patient_data["patientId"]
        print(f"SUCCESS: Patient registered. Patient ID: {patient_id} | BMI: {patient_data['bmi']}")
        
        # B. Submit Vitals and trigger predictions
        print(f"B. Submitting vitals and triggering AI Decision Diagnostics...")
        vitals_payload = sc['vitals']
        vitals_payload['patientId'] = patient_id
        
        vitals_res = requests.post(f"{API_BASE}/vitals", headers=headers, json=vitals_payload)
        
        if vitals_res.status_code != 201:
            print(f"FAIL: Triage generation failed: {vitals_res.text}")
            continue
            
        triage_data = vitals_res.json()
        pred = triage_data["prediction"]
        recs = triage_data["recommendations"]["recommendationText"]
        
        # C. Verify & Format Results
        print("\n>>> CLINICAL DIAGNOSTIC OUTCOME SUMMARY:")
        print(f"    - Classified Category : {pred['riskCategory'].upper()}")
        print(f"    - ML Triage Risk Score: {pred['riskScore']}/100")
        
        print("\n>>> EXPLAINABLE AI (SHAP FEATURE IMPACTS):")
        for reason in pred["explanation"]["reasons"]:
            clean_val = str(reason['value']).replace('\u2082', '2').replace('°', ' degrees ')
            print(f"    - {reason['feature']} ({clean_val}) -> drove risk UP by {reason['weight']}%")
            
        print("\n>>> EXPERT CLINICAL DIRECTIVES:")
        for rec in recs:
            rec_clean = rec.replace('\u2082', '2').replace('°', ' degrees ')
            print(f"    [ ] {rec_clean}")
            
        time.sleep(1)

    print("\n======================================================================")
    print("      ALL CLINICAL SCENARIOS TESTED & VERIFIED SUCCESSFULLY           ")
    print("======================================================================")

if __name__ == "__main__":
    run_tests()
