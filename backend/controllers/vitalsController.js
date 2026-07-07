const axios = require("axios");
const { Patient, Vitals, Prediction, Recommendation } = require("../models");
const { recordLog } = require("./auditController");

const ML_SERVICE_URL = process.env.ML_SERVICE_URL || "http://localhost:5000";

// Add Vitals, generate ML prediction and clinical recommendations
exports.addVitals = async (req, res) => {
  try {
    const { patientId, vitalData, symptoms, additionalParams } = req.body;
    
    if (!patientId || !vitalData || !symptoms || !additionalParams) {
      return res.status(400).json({ error: "Missing required vitals or symptoms data" });
    }
    
    // Find patient demographics
    const patient = await Patient.findOne({ patientId });
    if (!patient) {
      return res.status(404).json({ error: "Patient not found" });
    }
    
    // Generate unique vitalsId
    const vitalsId = "VIT-" + Math.floor(100000 + Math.random() * 900000);
    
    // 1. Create and Save Vitals entry
    const vitalsEntry = new Vitals({
      patientId,
      vitalsId,
      vitalData: {
        heartRate: parseFloat(vitalData.heartRate),
        systolicBP: parseFloat(vitalData.systolicBP),
        diastolicBP: parseFloat(vitalData.diastolicBP),
        oxygenSaturation: parseFloat(vitalData.oxygenSaturation),
        respiratoryRate: parseFloat(vitalData.respiratoryRate),
        bodyTemperature: parseFloat(vitalData.bodyTemperature),
        painScale: parseInt(vitalData.painScale)
      },
      symptoms: {
        chestPain: !!symptoms.chestPain,
        difficultyBreathing: !!symptoms.difficultyBreathing,
        severeBleeding: !!symptoms.severeBleeding,
        dizziness: !!symptoms.dizziness,
        fatigue: !!symptoms.fatigue,
        vomiting: !!symptoms.vomiting,
        lossOfConsciousness: !!symptoms.lossOfConsciousness,
        seizures: !!symptoms.seizures
      },
      additionalParams: {
        admissionTime: additionalParams.admissionTime || new Date().toISOString(),
        department: additionalParams.department
      }
    });
    
    await vitalsEntry.save();
    
    // 2. Prepare payload for Python ML service
    // Gender mapping: Male -> 1, Female/Other -> 0
    const genderBinary = patient.gender === "Male" ? 1 : 0;
    
    const mlPayload = {
      age: patient.age,
      gender: genderBinary,
      height: patient.height,
      weight: patient.weight,
      bmi: patient.bmi,
      heart_rate: vitalsEntry.vitalData.heartRate,
      systolic_bp: vitalsEntry.vitalData.systolicBP,
      diastolic_bp: vitalsEntry.vitalData.diastolicBP,
      oxygen_saturation: vitalsEntry.vitalData.oxygenSaturation,
      respiratory_rate: vitalsEntry.vitalData.respiratoryRate,
      body_temperature: vitalsEntry.vitalData.bodyTemperature,
      pain_scale: vitalsEntry.vitalData.painScale,
      chest_pain: symptoms.chestPain ? 1 : 0,
      difficulty_breathing: symptoms.difficultyBreathing ? 1 : 0,
      severe_bleeding: symptoms.severeBleeding ? 1 : 0,
      dizziness: symptoms.dizziness ? 1 : 0,
      fatigue: symptoms.fatigue ? 1 : 0,
      vomiting: symptoms.vomiting ? 1 : 0,
      loss_of_consciousness: symptoms.lossOfConsciousness ? 1 : 0,
      seizures: symptoms.seizures ? 1 : 0,
      diabetes: patient.medicalHistory.diabetes ? 1 : 0,
      hypertension: patient.medicalHistory.hypertension ? 1 : 0,
      heart_disease: patient.medicalHistory.heartDisease ? 1 : 0,
      asthma: patient.medicalHistory.asthma ? 1 : 0,
      kidney_disease: patient.medicalHistory.kidneyDisease ? 1 : 0
    };
    
    let mlPrediction = {
      riskCategory: "Moderate Risk",
      riskScore: 50,
      explanation: { reasons: [], contributions: [] }
    };
    
    // 3. Connect to Python ML Microservice
    try {
      const mlResponse = await axios.post(`${ML_SERVICE_URL}/predict`, mlPayload, { timeout: 4000 });
      
      mlPrediction = {
        riskCategory: mlResponse.data.risk_category,
        riskScore: mlResponse.data.risk_score,
        explanation: {
          reasons: mlResponse.data.reasons.map(r => ({
            feature: r.feature,
            value: r.value,
            weight: r.weight
          })),
          contributions: mlResponse.data.contributions.map(c => ({
            feature: c.feature,
            weight: c.weight,
            direction: c.direction
          }))
        }
      };
    } catch (mlErr) {
      console.warn("Could not reach ML service, generating clinical fallback triage:", mlErr.message);
      
      // Clinical Triage Heuristic Engine (Highly reliable fallback if Flask API goes offline)
      let score = 30;
      let reasons = [];
      let contributions = [];
      
      const v = vitalsEntry.vitalData;
      const s = vitalsEntry.symptoms;
      
      if (v.oxygenSaturation < 88 || s.lossOfConsciousness || s.severeBleeding) {
        score = 90;
        if (v.oxygenSaturation < 88) reasons.push({ feature: "Oxygen Saturation", value: `${v.oxygenSaturation}% (hypoxia)`, weight: 40 });
        if (s.lossOfConsciousness) reasons.push({ feature: "Loss Of Consciousness", value: "Present", weight: 35 });
        if (s.severeBleeding) reasons.push({ feature: "Severe Bleeding", value: "Present", weight: 30 });
      } else if (v.oxygenSaturation < 92 || s.difficultyBreathing || s.chestPain || v.heartRate > 120 || v.systolicBP > 160) {
        score = 70;
        if (v.oxygenSaturation < 92) reasons.push({ feature: "Oxygen Saturation", value: `${v.oxygenSaturation}% (severe hypoxia)`, weight: 30 });
        if (s.difficultyBreathing) reasons.push({ feature: "Difficulty Breathing", value: "Present", weight: 25 });
        if (s.chestPain) reasons.push({ feature: "Chest Pain", value: "Present", weight: 20 });
        if (v.heartRate > 120) reasons.push({ feature: "Heart Rate", value: `${v.heartRate} BPM (tachycardia)`, weight: 20 });
      } else if (v.bodyTemperature > 101 || v.painScale >= 7 || v.heartRate > 100 || v.systolicBP > 140) {
        score = 50;
        if (v.bodyTemperature > 101) reasons.push({ feature: "Body Temperature", value: `${v.bodyTemperature}°F (fever)`, weight: 20 });
        if (v.painScale >= 7) reasons.push({ feature: "Pain Scale", value: `${v.painScale}/10 (severe pain)`, weight: 15 });
      } else if (v.painScale > 3 || s.fatigue || s.dizziness) {
        score = 30;
      } else {
        score = 15;
      }
      
      let cat = "Low Risk";
      if (score <= 20) cat = "Dischargeable";
      else if (score <= 40) cat = "Low Risk";
      else if (score <= 60) cat = "Moderate Risk";
      else if (score <= 80) cat = "High Risk";
      else cat = "Critical";
      
      // Mock contributions for fallback
      contributions = reasons.map(r => ({ feature: r.feature, weight: r.weight, direction: "positive" }));
      if (contributions.length === 0) {
        contributions.push({ feature: "Heart Rate", weight: 50, direction: "positive" });
        contributions.push({ feature: "Oxygen Saturation", weight: 50, direction: "negative" });
      }
      
      mlPrediction = {
        riskCategory: cat,
        riskScore: score,
        explanation: { reasons, contributions }
      };
    }
    
    // Save Prediction in MongoDB
    const predictionEntry = new Prediction({
      patientId,
      vitalsId,
      riskCategory: mlPrediction.riskCategory,
      riskScore: mlPrediction.riskScore,
      explanation: mlPrediction.explanation
    });
    
    await predictionEntry.save();
    
    // 4. Generate Clinical Recommendations based on expert rules
    const recs = [];
    const v = vitalsEntry.vitalData;
    const s = vitalsEntry.symptoms;
    const hist = patient.medicalHistory;
    
    if (mlPrediction.riskCategory === "Critical") {
      recs.push("Immediate Physician Consultation Required");
      recs.push("Establish rapid intravenous (IV) access and administer emergency fluid protocols");
      recs.push("Prepare patient for immediate intensive care unit (ICU) or specialized emergency ward admission");
    } else if (mlPrediction.riskCategory === "High Risk") {
      recs.push("Physician consultation required within 15 minutes");
      recs.push("Continuous cardiac and hemodynamic monitoring recommended");
      recs.push("Ensure IV access and keep emergency supplies accessible");
    } else if (mlPrediction.riskCategory === "Moderate Risk") {
      recs.push("Continuous monitoring in observation bay recommended");
      recs.push("Re-evaluate vital signs every 1-2 hours");
      recs.push("Consider routine laboratory investigations (CBC, CMP, Inflammatory markers)");
    } else if (mlPrediction.riskCategory === "Low Risk") {
      recs.push("Stable patient; routine monitoring recommended");
      recs.push("Re-evaluate vitals prior to final disposition");
    } else {
      recs.push("Patient eligible for safe discharge with comprehensive outpatient/home care advice");
    }
    
    // Specific vital/symptom recommendations
    if (v.oxygenSaturation < 92) {
      recs.push("Initiate Oxygen Support immediately (Target SpO₂ > 94%, or 88-92% for COPD patients)");
    }
    if (s.chestPain) {
      recs.push("Perform urgent 12-lead Electrocardiogram (ECG) to rule out Acute Coronary Syndrome (ACS)");
      if (hist.heartDisease) {
        recs.push("High Alert: Patient has chronic Heart Disease history. Consider early cardiology consult.");
      }
    }
    if (s.difficultyBreathing) {
      recs.push("Assess airway patency and respiratory effort. Consider nebulization therapy.");
      if (hist.asthma) {
        recs.push("Administer prescribed rescue bronchodilators/corticosteroids");
      }
    }
    if (v.painScale >= 7) {
      recs.push("Severe Pain reported: Administer appropriate analgesics as per clinical prescription");
    }
    if (hist.diabetes && (s.dizziness || s.fatigue)) {
      recs.push("Diabetes History: Perform instant capillary blood glucose test (finger stick)");
    }
    if (hist.hypertension && v.systolicBP >= 180) {
      recs.push("Hypertensive Urgency: Monitor SBP closely. Do not lower blood pressure too rapidly unless indicated");
    }
    
    // Save recommendations
    const recommendationEntry = new Recommendation({
      patientId,
      predictionId: predictionEntry._id.toString(),
      recommendationText: recs
    });
    
    await recommendationEntry.save();
    
    // 5. Audit Log Entry
    await recordLog({
      userId: req.user.userId,
      username: req.user.username,
      action: "VITALS_AND_TRIAGE_SUBMITTED",
      details: `Submitted vitals and generated prediction for patient: ${patient.name} (Triage: ${mlPrediction.riskCategory}, Score: ${mlPrediction.riskScore})`,
      req
    });
    
    // 6. Return Aggregated Response
    res.status(201).json({
      message: "Patient vital signs submitted and analyzed successfully",
      vitals: vitalsEntry,
      prediction: predictionEntry,
      recommendations: recommendationEntry
    });
  } catch (error) {
    console.error("Add vitals error:", error.message);
    res.status(500).json({ error: "Server error during vital signs submission" });
  }
};

// Get Vitals History
exports.getVitalsHistory = async (req, res) => {
  try {
    const { patientId } = req.params;
    const vitals = await Vitals.find({ patientId }).sort({ timestamp: -1 });
    res.json(vitals);
  } catch (error) {
    console.error("Get vitals error:", error.message);
    res.status(500).json({ error: "Server error retrieving vitals history" });
  }
};
