import numpy as np
import pandas as pd
import os

def generate_patient_record(category_target):
    """
    Generates a single patient record tailored to a target risk category:
    0: Dischargeable (Score 0-20)
    1: Low Risk (Score 21-40)
    2: Moderate Risk (Score 41-60)
    3: High Risk (Score 61-80)
    4: Critical (Score 81-100)
    """
    # Core demographics
    age = int(np.random.randint(18, 90))
    gender = int(np.random.choice([0, 1]))  # 0: Female, 1: Male
    height = float(round(np.random.normal(168, 10), 1))
    weight = float(round(np.random.normal(72, 15), 1))
    # BMI calculation
    bmi = float(round(weight / ((height / 100) ** 2), 1))

    # Initialize clinical parameters
    heart_rate = 72
    systolic_bp = 120
    diastolic_bp = 80
    oxygen_saturation = 98
    respiratory_rate = 16
    body_temperature = 98.6
    
    # Symptoms
    chest_pain = 0
    difficulty_breathing = 0
    severe_bleeding = 0
    dizziness = 0
    fatigue = 0
    vomiting = 0
    loss_of_consciousness = 0
    seizures = 0

    # Medical History
    diabetes = int(np.random.choice([0, 1], p=[0.8, 0.2]))
    hypertension = int(np.random.choice([0, 1], p=[0.75, 0.25]))
    heart_disease = int(np.random.choice([0, 1], p=[0.9, 0.1]))
    asthma = int(np.random.choice([0, 1], p=[0.85, 0.15]))
    kidney_disease = int(np.random.choice([0, 1], p=[0.95, 0.05]))

    # Pain scale (1-10)
    pain_scale = 1

    if category_target == 0:  # Dischargeable
        # Normal vitals
        heart_rate = int(np.random.randint(60, 85))
        systolic_bp = int(np.random.randint(110, 125))
        diastolic_bp = int(np.random.randint(70, 85))
        oxygen_saturation = int(np.random.randint(97, 100))
        respiratory_rate = int(np.random.randint(12, 18))
        body_temperature = float(round(np.random.uniform(97.5, 99.0), 1))
        
        # Low symptoms and history
        fatigue = int(np.random.choice([0, 1], p=[0.9, 0.1]))
        pain_scale = int(np.random.randint(1, 3))
        # Mostly young
        age = int(np.random.randint(18, 45))
        
    elif category_target == 1:  # Low Risk
        # Near normal vitals
        heart_rate = int(np.random.randint(60, 95))
        systolic_bp = int(np.random.randint(120, 135))
        diastolic_bp = int(np.random.randint(75, 89))
        oxygen_saturation = int(np.random.randint(95, 98))
        respiratory_rate = int(np.random.randint(14, 20))
        body_temperature = float(round(np.random.uniform(97.0, 99.5), 1))
        
        # Minor symptoms
        fatigue = int(np.random.choice([0, 1], p=[0.7, 0.3]))
        dizziness = int(np.random.choice([0, 1], p=[0.85, 0.15]))
        pain_scale = int(np.random.randint(2, 5))
        
    elif category_target == 2:  # Moderate Risk
        # Mildly abnormal vitals
        heart_rate = int(np.random.choice([np.random.randint(95, 110), np.random.randint(50, 60)]))
        systolic_bp = int(np.random.choice([np.random.randint(130, 149), np.random.randint(90, 100)]))
        diastolic_bp = int(np.random.randint(85, 95))
        oxygen_saturation = int(np.random.randint(92, 95))
        respiratory_rate = int(np.random.randint(18, 22))
        body_temperature = float(round(np.random.choice([np.random.uniform(99.6, 101.5), np.random.uniform(96.0, 96.9)]), 1))
        
        # Moderate symptoms
        dizziness = int(np.random.choice([0, 1], p=[0.5, 0.5]))
        vomiting = int(np.random.choice([0, 1], p=[0.6, 0.4]))
        fatigue = int(np.random.choice([0, 1], p=[0.4, 0.6]))
        pain_scale = int(np.random.randint(4, 7))
        
        # Add a chronic condition
        if np.random.rand() > 0.5:
            diabetes = 1
            hypertension = 1

    elif category_target == 3:  # High Risk
        # Severely abnormal vitals
        heart_rate = int(np.random.choice([np.random.randint(110, 129), np.random.randint(40, 49)]))
        systolic_bp = int(np.random.choice([np.random.randint(150, 179), np.random.randint(80, 89)]))
        diastolic_bp = int(np.random.choice([np.random.randint(95, 109), np.random.randint(50, 59)]))
        oxygen_saturation = int(np.random.randint(85, 91))
        respiratory_rate = int(np.random.randint(22, 28))
        body_temperature = float(round(np.random.choice([np.random.uniform(101.6, 103.5), np.random.uniform(95.0, 95.9)]), 1))
        
        # Serious symptoms
        chest_pain = int(np.random.choice([0, 1], p=[0.6, 0.4]))
        difficulty_breathing = int(np.random.choice([0, 1], p=[0.3, 0.7]))
        pain_scale = int(np.random.randint(6, 9))
        
        # Elevated age and history
        age = int(np.random.randint(55, 85))
        if np.random.rand() > 0.3:
            heart_disease = 1
            asthma = 1

    elif category_target == 4:  # Critical
        # Extreme vitals
        heart_rate = int(np.random.choice([np.random.randint(130, 170), np.random.randint(30, 39)]))
        systolic_bp = int(np.random.choice([np.random.randint(180, 220), np.random.randint(50, 79)]))
        diastolic_bp = int(np.random.choice([np.random.randint(110, 125), np.random.randint(30, 49)]))
        oxygen_saturation = int(np.random.randint(70, 84))
        respiratory_rate = int(np.random.choice([np.random.randint(28, 40), np.random.randint(5, 8)]))
        body_temperature = float(round(np.random.choice([np.random.uniform(103.6, 106.0), np.random.uniform(93.0, 94.9)]), 1))
        
        # Emergency symptoms
        loss_of_consciousness = int(np.random.choice([0, 1], p=[0.4, 0.6]))
        severe_bleeding = int(np.random.choice([0, 1], p=[0.7, 0.3]))
        seizures = int(np.random.choice([0, 1], p=[0.8, 0.2]))
        chest_pain = int(np.random.choice([0, 1], p=[0.3, 0.7]))
        difficulty_breathing = 1
        pain_scale = int(np.random.randint(8, 11))
        
        # High prevalence of history
        age = int(np.random.randint(60, 95))
        heart_disease = int(np.random.choice([0, 1], p=[0.3, 0.7]))
        kidney_disease = int(np.random.choice([0, 1], p=[0.7, 0.3]))

    # Now calculate clinical points to generate a consistent score
    points = 0
    
    # 1. SpO2 score
    if oxygen_saturation >= 96:
        points += 0
    elif oxygen_saturation >= 94:
        points += 5
    elif oxygen_saturation >= 92:
        points += 12
    elif oxygen_saturation >= 88:
        points += 25
    else:
        points += 40
        
    # 2. HR score
    if 60 <= heart_rate <= 90:
        points += 0
    elif (50 <= heart_rate < 60) or (90 < heart_rate <= 100):
        points += 4
    elif (40 <= heart_rate < 50) or (100 < heart_rate <= 119):
        points += 10
    else:
        points += 20
        
    # 3. SBP score
    if 100 <= systolic_bp <= 129:
        points += 0
    elif (90 <= systolic_bp < 100) or (129 < systolic_bp <= 139):
        points += 3
    elif (80 <= systolic_bp < 90) or (139 < systolic_bp <= 159):
        points += 8
    else:
        points += 18
        
    # 4. RR score
    if 12 <= respiratory_rate <= 20:
        points += 0
    elif (9 <= respiratory_rate < 12) or (20 < respiratory_rate <= 24):
        points += 4
    else:
        points += 15
        
    # 5. Temp score
    if 96.8 <= body_temperature <= 99.5:
        points += 0
    elif (95.9 <= body_temperature < 96.8) or (99.5 < body_temperature <= 100.4):
        points += 3
    else:
        points += 10
        
    # 6. Symptoms
    if loss_of_consciousness:
        points += 35
    if severe_bleeding:
        points += 30
    if chest_pain:
        points += 30 if heart_disease else 20
    if difficulty_breathing:
        points += 25 if asthma else 20
    if seizures:
        points += 25
    if dizziness:
        points += 8
    if vomiting:
        points += 8
    if fatigue:
        points += 5
        
    # 7. Pain Scale
    if pain_scale >= 8:
        points += 12
    elif pain_scale >= 5:
        points += 6
    elif pain_scale >= 3:
        points += 3
        
    # 8. Age and History
    if age >= 65:
        points += 6
    points += (diabetes * 3) + (hypertension * 3) + (heart_disease * 4) + (asthma * 3) + (kidney_disease * 4)

    # Let's map points into the score range corresponding to the target category
    # Categories:
    # 0 (Dischargeable): 0 - 20
    # 1 (Low Risk): 21 - 40
    # 2 (Moderate Risk): 41 - 60
    # 3 (High Risk): 61 - 80
    # 4 (Critical): 81 - 100
    
    base_min = category_target * 20
    base_max = base_min + 20
    
    # Use points to interpolate a score within the base_min to base_max range
    # Let's assume a points scale between 0 and 150
    interpolated_offset = int((points / 150.0) * 20)
    interpolated_offset = min(19, max(0, interpolated_offset))
    
    # Add a bit of small random jitter
    score = base_min + interpolated_offset + int(np.random.randint(0, 2))
    score = min(100, max(0, score))
    
    # Keep score inside bounds of the target category
    if score < base_min:
        score = base_min
    if score > base_max:
        score = base_max if category_target == 4 else base_max - 1
        
    # Map score to label
    labels = ["Dischargeable", "Low Risk", "Moderate Risk", "High Risk", "Critical"]
    category_label = labels[category_target]
    
    return {
        "age": age,
        "gender": gender,
        "height": height,
        "weight": weight,
        "bmi": bmi,
        "heart_rate": heart_rate,
        "systolic_bp": systolic_bp,
        "diastolic_bp": diastolic_bp,
        "oxygen_saturation": oxygen_saturation,
        "respiratory_rate": respiratory_rate,
        "body_temperature": body_temperature,
        "chest_pain": chest_pain,
        "difficulty_breathing": difficulty_breathing,
        "severe_bleeding": severe_bleeding,
        "dizziness": dizziness,
        "fatigue": fatigue,
        "vomiting": vomiting,
        "loss_of_consciousness": loss_of_consciousness,
        "seizures": seizures,
        "diabetes": diabetes,
        "hypertension": hypertension,
        "heart_disease": heart_disease,
        "asthma": asthma,
        "kidney_disease": kidney_disease,
        "pain_scale": pain_scale,
        "risk_score": score,
        "risk_category": category_label
    }

def generate_balanced_dataset(output_path, num_records=2250):
    """
    Generates and saves a perfectly balanced triage dataset.
    """
    records_per_class = num_records // 5
    dataset = []
    
    for cat in range(5):
        for _ in range(records_per_class):
            record = generate_patient_record(cat)
            dataset.append(record)
            
    df = pd.DataFrame(dataset)
    # Shuffle the dataset
    df = df.sample(frac=1.0).reset_index(drop=True)
    
    # Ensure directory exists
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    df.to_csv(output_path, index=False)
    print(f"Balanced clinical dataset successfully saved to {output_path} with {len(df)} records.")
    print("Class distribution:")
    print(df["risk_category"].value_counts())

if __name__ == "__main__":
    current_dir = os.path.dirname(os.path.abspath(__file__))
    data_path = os.path.join(current_dir, "data", "triage_dataset.csv")
    generate_balanced_dataset(data_path, num_records=50000)
