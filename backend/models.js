const mongoose = require("mongoose");
const { Schema } = mongoose;

// User Schema
const UserSchema = new Schema({
  userId: { type: String, required: true, unique: true },
  username: { type: String, required: true, unique: true },
  password: { type: String, required: true },
  role: { type: String, enum: ["Admin", "Nurse", "Doctor"], default: "Nurse" },
  createdAt: { type: Date, default: Date.now }
});

// Patient Schema
const PatientSchema = new Schema({
  patientId: { type: String, required: true, unique: true },
  name: { type: String, required: true },
  age: { type: Number, required: true },
  gender: { type: String, enum: ["Male", "Female", "Other"], required: true },
  height: { type: Number, required: true }, // cm
  weight: { type: Number, required: true }, // kg
  bmi: { type: Number, required: true }, // calculated
  medicalHistory: {
    diabetes: { type: Boolean, default: false },
    hypertension: { type: Boolean, default: false },
    heartDisease: { type: Boolean, default: false },
    asthma: { type: Boolean, default: false },
    kidneyDisease: { type: Boolean, default: false },
    currentMedications: [{ type: String }],
    previousSurgeries: [{ type: String }]
  },
  createdAt: { type: Date, default: Date.now }
});

// Vitals Schema
const VitalsSchema = new Schema({
  patientId: { type: String, required: true, index: true },
  vitalsId: { type: String, required: true, unique: true },
  vitalData: {
    heartRate: { type: Number, required: true },
    systolicBP: { type: Number, required: true },
    diastolicBP: { type: Number, required: true },
    oxygenSaturation: { type: Number, required: true },
    respiratoryRate: { type: Number, required: true },
    bodyTemperature: { type: Number, required: true },
    painScale: { type: Number, required: true } // 1-10
  },
  symptoms: {
    chestPain: { type: Boolean, default: false },
    difficultyBreathing: { type: Boolean, default: false },
    severeBleeding: { type: Boolean, default: false },
    dizziness: { type: Boolean, default: false },
    fatigue: { type: Boolean, default: false },
    vomiting: { type: Boolean, default: false },
    lossOfConsciousness: { type: Boolean, default: false },
    seizures: { type: Boolean, default: false }
  },
  additionalParams: {
    admissionTime: { type: String, default: () => new Date().toISOString() },
    department: { type: String, required: true }
  },
  timestamp: { type: Date, default: Date.now }
});

// Prediction Schema
const PredictionSchema = new Schema({
  patientId: { type: String, required: true, index: true },
  vitalsId: { type: String, required: true, index: true },
  riskCategory: { type: String, required: true }, // Dischargeable, Low, Moderate, High, Critical
  riskScore: { type: Number, required: true }, // 0-100
  explanation: {
    reasons: [
      {
        feature: { type: String },
        value: { type: String },
        weight: { type: Number }
      }
    ],
    contributions: [
      {
        feature: { type: String },
        weight: { type: Number },
        direction: { type: String }
      }
    ]
  },
  timestamp: { type: Date, default: Date.now }
});

// Recommendation Schema
const RecommendationSchema = new Schema({
  patientId: { type: String, required: true, index: true },
  predictionId: { type: String, required: true, index: true },
  recommendationText: [{ type: String, required: true }],
  timestamp: { type: Date, default: Date.now }
});

// Audit Log Schema
const AuditLogSchema = new Schema({
  userId: { type: String, required: true, index: true },
  username: { type: String, required: true },
  action: { type: String, required: true }, // e.g. "USER_LOGIN", "PATIENT_REGISTER", "VITALS_SUBMIT"
  details: { type: String },
  ipAddress: { type: String },
  timestamp: { type: Date, default: Date.now }
});

// Export Mongoose Models
module.exports = {
  User: mongoose.model("User", UserSchema),
  Patient: mongoose.model("Patient", PatientSchema),
  Vitals: mongoose.model("Vitals", VitalsSchema),
  Prediction: mongoose.model("Prediction", PredictionSchema),
  Recommendation: mongoose.model("Recommendation", RecommendationSchema),
  AuditLog: mongoose.model("AuditLog", AuditLogSchema)
};
