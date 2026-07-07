const express = require("express");
const mongoose = require("mongoose");
const cors = require("cors");
const bcrypt = require("bcryptjs");
const { User } = require("./models");

// Controllers
const authController = require("./controllers/authController");
const patientController = require("./controllers/patientController");
const vitalsController = require("./controllers/vitalsController");
const analyticsController = require("./controllers/analyticsController");

// Middleware
const authMiddleware = require("./middleware/auth");

// Load Environment variables
require("dotenv").config();

const app = express();
const PORT = process.env.PORT || 5001;
const MONGODB_URI = process.env.MONGODB_URI || "mongodb://127.0.0.1:27017/patient_triage";

// Express Middleware
app.use(cors());
app.use(express.json());

// Request logging middleware
app.use((req, res, next) => {
  console.log(`[${new Date().toISOString()}] ${req.method} ${req.url}`);
  next();
});

// Database Connection
mongoose
  .connect(MONGODB_URI)
  .then(async () => {
    console.log("Connected to MongoDB database successfully.");
    
    // Seed default credentials on empty boot
    await seedDefaultUsers();
  })
  .catch((err) => {
    console.error("Database connection failure:", err.message);
  });

// Seed function for immediate testing
async function seedDefaultUsers() {
  try {
    const userCount = await User.countDocuments();
    if (userCount === 0) {
      console.log("No clinicians found. Seeding default clinic credentials...");
      
      const salt = await bcrypt.genSalt(10);
      const adminPassword = await bcrypt.hash("admin123", salt);
      const nursePassword = await bcrypt.hash("nurse123", salt);
      
      const defaultAdmin = new User({
        userId: "USER-111111",
        username: "admin",
        password: adminPassword,
        role: "Admin"
      });
      
      const defaultNurse = new User({
        userId: "USER-222222",
        username: "nurse",
        password: nursePassword,
        role: "Nurse"
      });
      
      await defaultAdmin.save();
      await defaultNurse.save();
      
      console.log("--------------------------------------------------");
      console.log("Default Clinicians Seeded Successfully!");
      console.log("1. Admin Login: Username='admin', Password='admin123'");
      console.log("2. Nurse Login: Username='nurse', Password='nurse123'");
      console.log("--------------------------------------------------");
    }
  } catch (error) {
    console.error("Failed to seed default credentials:", error.message);
  }
}

// --- API ROUTING ---

// Public Authentication Routes
app.post("/api/auth/register", authController.register);
app.post("/api/auth/login", authController.login);

// Secure Routes (Requires JWT Authentication)
app.get("/api/auth/me", authMiddleware, authController.getMe);

// Patient CRUD APIs
app.post("/api/patients", authMiddleware, patientController.addPatient);
app.put("/api/patients/:id", authMiddleware, patientController.updatePatient);
app.get("/api/patients", authMiddleware, patientController.listPatients);
app.get("/api/patients/:id", authMiddleware, patientController.getPatient);
app.delete("/api/patients/:id", authMiddleware, patientController.deletePatient);

// Vitals & Clinical Predicton APIs
app.post("/api/vitals", authMiddleware, vitalsController.addVitals);
app.get("/api/vitals/patient/:patientId", authMiddleware, vitalsController.getVitalsHistory);

// Clinical Analytics & Audit APIs
app.get("/api/analytics/dashboard", authMiddleware, analyticsController.getDashboardAnalytics);
app.get("/api/analytics/audit-logs", authMiddleware, analyticsController.getAuditLogs);

// Health Check Endpoint
app.get("/health", (req, res) => {
  res.json({ status: "healthy", database: mongoose.connection.readyState === 1 ? "connected" : "disconnected" });
});

// Main error handler
app.use((err, req, res, next) => {
  console.error(err.stack);
  res.status(500).json({ error: "Something went wrong in the clinical server!" });
});

// Start Server
app.listen(PORT, () => {
  console.log(`Clinical Decision Support backend listening on Port ${PORT}`);
});
