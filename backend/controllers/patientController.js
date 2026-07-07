const { Patient, Vitals, Prediction, Recommendation } = require("../models");
const { recordLog } = require("./auditController");

// Add Patient
exports.addPatient = async (req, res) => {
  try {
    const { name, age, gender, height, weight, medicalHistory } = req.body;
    
    if (!name || !age || !gender || !height || !weight) {
      return res.status(400).json({ error: "Missing required patient demographics" });
    }
    
    // Automatically calculate BMI: Weight (kg) / Height (m)^2
    const heightInMeters = height / 100;
    const bmi = parseFloat((weight / (heightInMeters * heightInMeters)).toFixed(1));
    
    // Generate unique patientId
    const patientId = "PAT-" + Math.floor(100000 + Math.random() * 900000);
    
    const patient = new Patient({
      patientId,
      name,
      age: parseInt(age),
      gender,
      height: parseFloat(height),
      weight: parseFloat(weight),
      bmi,
      medicalHistory: medicalHistory || {}
    });
    
    await patient.save();
    
    // Audit Log
    await recordLog({
      userId: req.user.userId,
      username: req.user.username,
      action: "PATIENT_REGISTERED",
      details: `Registered new patient: ${name} (ID: ${patientId})`,
      req
    });
    
    res.status(201).json({
      message: "Patient registered successfully",
      patient
    });
  } catch (error) {
    console.error("Add patient error:", error.message);
    res.status(500).json({ error: "Server error registering patient" });
  }
};

// Update Patient
exports.updatePatient = async (req, res) => {
  try {
    const { id } = req.params; // Mongoose _id or patientId? Let's check both
    const { name, age, gender, height, weight, medicalHistory } = req.body;
    
    let patient = await Patient.findOne({ $or: [{ _id: id.match(/^[0-9a-fA-F]{24}$/) ? id : null }, { patientId: id }] });
    if (!patient) {
      return res.status(404).json({ error: "Patient not found" });
    }
    
    if (name) patient.name = name;
    if (age) patient.age = parseInt(age);
    if (gender) patient.gender = gender;
    
    // Recalculate BMI if height or weight changes
    if (height) patient.height = parseFloat(height);
    if (weight) patient.weight = parseFloat(weight);
    if (height || weight) {
      const heightInMeters = patient.height / 100;
      patient.bmi = parseFloat((patient.weight / (heightInMeters * heightInMeters)).toFixed(1));
    }
    
    if (medicalHistory) {
      patient.medicalHistory = {
        ...patient.medicalHistory.toObject(),
        ...medicalHistory
      };
    }
    
    await patient.save();
    
    // Audit Log
    await recordLog({
      userId: req.user.userId,
      username: req.user.username,
      action: "PATIENT_UPDATED",
      details: `Updated patient details: ${patient.name} (ID: ${patient.patientId})`,
      req
    });
    
    res.json({
      message: "Patient details updated successfully",
      patient
    });
  } catch (error) {
    console.error("Update patient error:", error.message);
    res.status(500).json({ error: "Server error updating patient details" });
  }
};

// Get Patient Details (including current vitals & prediction history)
exports.getPatient = async (req, res) => {
  try {
    const { id } = req.params;
    
    const patient = await Patient.findOne({ $or: [{ _id: id.match(/^[0-9a-fA-F]{24}$/) ? id : null }, { patientId: id }] });
    if (!patient) {
      return res.status(404).json({ error: "Patient not found" });
    }
    
    // Retrieve associated history
    const vitals = await Vitals.find({ patientId: patient.patientId }).sort({ timestamp: -1 });
    const predictions = await Prediction.find({ patientId: patient.patientId }).sort({ timestamp: -1 });
    const recommendations = await Recommendation.find({ patientId: patient.patientId }).sort({ timestamp: -1 });
    
    // Audit Log
    await recordLog({
      userId: req.user.userId,
      username: req.user.username,
      action: "PATIENT_RECORD_VIEWED",
      details: `Viewed record for patient: ${patient.name} (ID: ${patient.patientId})`,
      req
    });
    
    res.json({
      patient,
      history: {
        vitals,
        predictions,
        recommendations
      }
    });
  } catch (error) {
    console.error("Get patient error:", error.message);
    res.status(500).json({ error: "Server error retrieving patient profile" });
  }
};

// List Patients (with optional search filter)
exports.listPatients = async (req, res) => {
  try {
    const { search } = req.query;
    let query = {};
    
    if (search) {
      query = {
        $or: [
          { name: { $regex: search, $options: "i" } },
          { patientId: { $regex: search, $options: "i" } }
        ]
      };
    }
    
    // Find all patients
    const patients = await Patient.find(query).sort({ createdAt: -1 });
    
    // Fetch latest prediction for each patient to display on the board
    const patientsWithStatus = await Promise.all(
      patients.map(async (patient) => {
        const latestPrediction = await Prediction.findOne({ patientId: patient.patientId }).sort({ timestamp: -1 });
        return {
          ...patient.toObject(),
          status: latestPrediction ? {
            riskCategory: latestPrediction.riskCategory,
            riskScore: latestPrediction.riskScore,
            timestamp: latestPrediction.timestamp
          } : null
        };
      })
    );
    
    res.json(patientsWithStatus);
  } catch (error) {
    console.error("List patients error:", error.message);
    res.status(500).json({ error: "Server error listing patients" });
  }
};

// Delete Patient
exports.deletePatient = async (req, res) => {
  try {
    const { id } = req.params;
    
    const patient = await Patient.findOne({ $or: [{ _id: id.match(/^[0-9a-fA-F]{24}$/) ? id : null }, { patientId: id }] });
    if (!patient) {
      return res.status(404).json({ error: "Patient not found" });
    }
    
    const patientId = patient.patientId;
    const patientName = patient.name;
    
    // Cascade delete related records
    await Patient.deleteOne({ patientId });
    await Vitals.deleteMany({ patientId });
    await Prediction.deleteMany({ patientId });
    await Recommendation.deleteMany({ patientId });
    
    // Audit Log
    await recordLog({
      userId: req.user.userId,
      username: req.user.username,
      action: "PATIENT_RECORD_DELETED",
      details: `Permanently deleted patient record and all histories for: ${patientName} (ID: ${patientId})`,
      req
    });
    
    res.json({
      message: "Patient and all associated clinical histories permanently deleted"
    });
  } catch (error) {
    console.error("Delete patient error:", error.message);
    res.status(500).json({ error: "Server error deleting patient record" });
  }
};
