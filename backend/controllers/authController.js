const bcrypt = require("bcryptjs");
const jwt = require("jsonwebtoken");
const { User } = require("../models");
const { recordLog } = require("./auditController");

const JWT_SECRET = process.env.JWT_SECRET || "supersecretkeyforclinicaltriageapp";

// Register Clinician
exports.register = async (req, res) => {
  try {
    const { username, password, role } = req.body;
    
    if (!username || !password) {
      return res.status(400).json({ error: "Username and password are required" });
    }
    
    // Check if user already exists
    let user = await User.findOne({ username });
    if (user) {
      return res.status(400).json({ error: "Username is already registered" });
    }
    
    // Generate unique userId
    const userId = "USER-" + Math.floor(100000 + Math.random() * 900000);
    
    // Hash password
    const salt = await bcrypt.genSalt(10);
    const hashedPassword = await bcrypt.hash(password, salt);
    
    user = new User({
      userId,
      username,
      password: hashedPassword,
      role: role || "Nurse"
    });
    
    await user.save();
    
    // Log audit trail
    await recordLog({
      userId: user.userId,
      username: user.username,
      action: "CLINICIAN_REGISTERED",
      details: `New clinician account created with role: ${user.role}`,
      req
    });
    
    res.status(201).json({
      message: "Clinician successfully registered",
      user: {
        userId: user.userId,
        username: user.username,
        role: user.role
      }
    });
  } catch (error) {
    console.error("Register error:", error.message);
    res.status(500).json({ error: "Server error during registration" });
  }
};

// Login Clinician
exports.login = async (req, res) => {
  try {
    const { username, password } = req.body;
    
    if (!username || !password) {
      return res.status(400).json({ error: "Username and password are required" });
    }
    
    // Find user
    const user = await User.findOne({ username });
    if (!user) {
      return res.status(400).json({ error: "Invalid credentials" });
    }
    
    // Compare password
    const isMatch = await bcrypt.compare(password, user.password);
    if (!isMatch) {
      return res.status(400).json({ error: "Invalid credentials" });
    }
    
    // Sign JWT Token
    const payload = {
      userId: user.userId,
      username: user.username,
      role: user.role
    };
    
    const token = jwt.sign(payload, JWT_SECRET, { expiresIn: "8h" });
    
    // Log audit trail
    await recordLog({
      userId: user.userId,
      username: user.username,
      action: "CLINICIAN_LOGIN",
      details: `Clinician logged in successfully`,
      req
    });
    
    res.json({
      token,
      user: {
        userId: user.userId,
        username: user.username,
        role: user.role
      }
    });
  } catch (error) {
    console.error("Login error:", error.message);
    res.status(500).json({ error: "Server error during login" });
  }
};

// Get current logged-in user details
exports.getMe = async (req, res) => {
  try {
    const user = await User.findOne({ userId: req.user.userId }).select("-password");
    if (!user) {
      return res.status(404).json({ error: "User not found" });
    }
    res.json(user);
  } catch (error) {
    console.error("GetMe error:", error.message);
    res.status(500).json({ error: "Server error retrieving profile" });
  }
};
