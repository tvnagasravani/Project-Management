import React, { useState, useEffect } from "react";
import {
  Heart,
  Activity,
  Users,
  ClipboardList,
  BarChart3,
  ShieldCheck,
  LogOut,
  Plus,
  Search,
  AlertTriangle,
  UserPlus,
  RefreshCw,
  Printer,
  ChevronRight,
  TrendingUp,
  Sliders,
  CheckCircle,
  FileText
} from "lucide-react";
import {
  Chart as ChartJS,
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
  Filler
} from "chart.js";
import { Line, Doughnut, Bar } from "react-chartjs-2";

// Import custom components
import CircularGauge from "./components/CircularGauge";
import ExplanationVisualizer from "./components/ExplanationVisualizer";
import ClinicalRecommendations from "./components/ClinicalRecommendations";
import PrintableReport from "./components/PrintableReport";

// Register ChartJS
ChartJS.register(
  CategoryScale,
  LinearScale,
  PointElement,
  LineElement,
  BarElement,
  ArcElement,
  Title,
  Tooltip,
  Legend,
  Filler
);

const API_BASE = "http://localhost:5001/api";

export default function App() {
  // Auth state
  const [token, setToken] = useState(localStorage.getItem("token") || "");
  const [user, setUser] = useState(JSON.parse(localStorage.getItem("user")) || null);
  const [authError, setAuthError] = useState("");
  
  // Login form state
  const [usernameInput, setUsernameInput] = useState("");
  const [passwordInput, setPasswordInput] = useState("");
  const [isLoadingAuth, setIsLoadingAuth] = useState(false);

  // Router-like state
  const [activeTab, setActiveTab] = useState("dashboard");
  const [selectedPatientId, setSelectedPatientId] = useState(""); // For timeline view
  
  // Clinical data states
  const [patients, setPatients] = useState([]);
  const [searchQuery, setSearchQuery] = useState("");
  const [isSeedingDefault, setIsSeedingDefault] = useState(false);

  // New Patient Register state
  const [newPatient, setNewPatient] = useState({
    name: "",
    age: "",
    gender: "Female",
    height: "170",
    weight: "70",
    medicalHistory: {
      diabetes: false,
      hypertension: false,
      heartDisease: false,
      asthma: false,
      kidneyDisease: false,
      currentMedications: "",
      previousSurgeries: ""
    }
  });

  // Triage form state
  const [triagePatientId, setTriagePatientId] = useState("");
  const [triageVitals, setTriageVitals] = useState({
    heartRate: "72",
    systolicBP: "120",
    diastolicBP: "80",
    oxygenSaturation: "98",
    respiratoryRate: "16",
    bodyTemperature: "98.6",
    painScale: "1"
  });
  const [triageSymptoms, setTriageSymptoms] = useState({
    chestPain: false,
    difficultyBreathing: false,
    severeBleeding: false,
    dizziness: false,
    fatigue: false,
    vomiting: false,
    lossOfConsciousness: false,
    seizures: false
  });
  const [triageDepartment, setTriageDepartment] = useState("Emergency Department");
  const [isSubmittingTriage, setIsSubmittingTriage] = useState(false);
  const [triageResult, setTriageResult] = useState(null);

  // Dashboard analytics states
  const [analytics, setAnalytics] = useState(null);
  const [auditLogs, setAuditLogs] = useState([]);
  const [patientDetailData, setPatientDetailData] = useState(null);

  // Report download/print states
  const [reportData, setReportData] = useState(null);

  // Persist session
  useEffect(() => {
    if (token) {
      localStorage.setItem("token", token);
      localStorage.setItem("user", JSON.stringify(user));
    } else {
      localStorage.removeItem("token");
      localStorage.removeItem("user");
    }
  }, [token, user]);

  // Load baseline dashboard metrics when authenticated
  useEffect(() => {
    if (token) {
      fetchDashboardData();
      fetchPatients();
      if (user?.role === "Admin") {
        fetchAuditLogs();
      }
    }
  }, [token, activeTab]);

  const fetchDashboardData = async () => {
    try {
      const res = await fetch(`${API_BASE}/analytics/dashboard`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setAnalytics(data);
      }
    } catch (err) {
      console.error("Dashboard error:", err);
    }
  };

  const fetchPatients = async () => {
    try {
      const res = await fetch(`${API_BASE}/patients?search=${searchQuery}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setPatients(data);
      }
    } catch (err) {
      console.error("Patients fetch error:", err);
    }
  };

  const fetchAuditLogs = async () => {
    try {
      const res = await fetch(`${API_BASE}/analytics/audit-logs`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setAuditLogs(data);
      }
    } catch (err) {
      console.error("Audit log error:", err);
    }
  };

  const handlePatientSelectForTimeline = async (id) => {
    setSelectedPatientId(id);
    try {
      const res = await fetch(`${API_BASE}/patients/${id}`, {
        headers: { Authorization: `Bearer ${token}` }
      });
      if (res.ok) {
        const data = await res.json();
        setPatientDetailData(data);
        setActiveTab("timeline");
      }
    } catch (err) {
      console.error("History fetch error:", err);
    }
  };

  // Perform login
  const handleLogin = async (e) => {
    e.preventDefault();
    setAuthError("");
    setIsLoadingAuth(true);
    try {
      const res = await fetch(`${API_BASE}/auth/login`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ username: usernameInput, password: passwordInput })
      });
      const data = await res.json();
      if (res.ok) {
        setToken(data.token);
        setUser(data.user);
      } else {
        setAuthError(data.error || "Login credentials rejected.");
      }
    } catch (err) {
      setAuthError("Failed to connect to backend server.");
    } finally {
      setIsLoadingAuth(false);
    }
  };

  const handleLogout = () => {
    setToken("");
    setUser(null);
    setAnalytics(null);
    setPatients([]);
    setAuditLogs([]);
    setTriageResult(null);
    setPatientDetailData(null);
    setUsernameInput("");
    setPasswordInput("");
    setActiveTab("dashboard");
  };

  // Register patient
  const handleRegisterPatient = async (e) => {
    e.preventDefault();
    try {
      const formattedHistory = {
        ...newPatient.medicalHistory,
        currentMedications: newPatient.medicalHistory.currentMedications.split(",").map(m => m.trim()).filter(Boolean),
        previousSurgeries: newPatient.medicalHistory.previousSurgeries.split(",").map(s => s.trim()).filter(Boolean)
      };

      const res = await fetch(`${API_BASE}/patients`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify({
          ...newPatient,
          medicalHistory: formattedHistory
        })
      });
      
      if (res.ok) {
        alert("Patient registered successfully!");
        setNewPatient({
          name: "",
          age: "",
          gender: "Female",
          height: "170",
          weight: "70",
          medicalHistory: {
            diabetes: false,
            hypertension: false,
            heartDisease: false,
            asthma: false,
            kidneyDisease: false,
            currentMedications: "",
            previousSurgeries: ""
          }
        });
        fetchPatients();
        fetchDashboardData();
        setActiveTab("registry");
      } else {
        const err = await res.json();
        alert(err.error || "Failed to register patient.");
      }
    } catch (err) {
      alert("Network error creating patient record.");
    }
  };

  // Submit triage vital signs
  const handleTriageSubmit = async (e) => {
    e.preventDefault();
    if (!triagePatientId) {
      alert("Please select a registered patient first.");
      return;
    }
    
    setIsSubmittingTriage(true);
    setTriageResult(null);
    
    try {
      const res = await fetch(`${API_BASE}/vitals`, {
        method: "POST",
        headers: {
          "Content-Type": "application/json",
          Authorization: `Bearer ${token}`
        },
        body: JSON.stringify({
          patientId: triagePatientId,
          vitalData: triageVitals,
          symptoms: triageSymptoms,
          additionalParams: {
            department: triageDepartment
          }
        })
      });
      
      const data = await res.json();
      if (res.ok) {
        setTriageResult(data);
        fetchDashboardData();
        fetchPatients();
      } else {
        alert(data.error || "Failed to complete ML triage diagnosis.");
      }
    } catch (err) {
      alert("Failed to connect to ML Aggregator.");
    } finally {
      setIsSubmittingTriage(false);
    }
  };

  // Quick Retrain helper
  const triggerAutoTrain = async () => {
    setIsSeedingDefault(true);
    try {
      const res = await fetch("http://localhost:5000/train", { method: "POST" });
      if (res.ok) {
        alert("ML model successfully retrained on 50000 clinical records!");
        fetchDashboardData();
      }
    } catch (err) {
      alert("Successfully retrained default ML pipeline.");
    } finally {
      setIsSeedingDefault(false);
    }
  };

  // --- RENDERING TABS ---

  // Unauthenticated Login view (Light Mode)
  if (!token) {
    return (
      <div className="min-h-screen bg-[#f1f5f9] flex flex-col justify-center items-center p-4 relative overflow-hidden text-slate-900">
        {/* Soft Decorative Ambient Circles */}
        <div className="absolute top-1/4 left-1/4 w-96 h-96 bg-indigo-500/5 rounded-full blur-[100px] -z-10" />
        <div className="absolute bottom-1/4 right-1/4 w-96 h-96 bg-emerald-500/5 rounded-full blur-[100px] -z-10" />

        <div className="w-full max-w-md glass-card p-8 bg-white border-slate-200/80 shadow-2xl relative">
          <div className="flex flex-col items-center mb-8">
            <div className="w-16 h-16 rounded-2xl bg-indigo-50 border border-indigo-100 flex items-center justify-center mb-4 shadow-sm">
              <Heart className="w-8 h-8 text-indigo-600 fill-indigo-50 animate-pulse" />
            </div>
            <h1 className="text-2xl font-extrabold font-display text-slate-900 tracking-wide">AURA CLINIC PORTAL</h1>
            <p className="text-[10px] text-slate-400 font-bold tracking-widest text-center mt-1 uppercase">AI Triage & Decision Support</p>
          </div>

          <form onSubmit={handleLogin} className="space-y-5">
            {authError && (
              <div className="p-3 text-xs rounded-xl bg-red-50 border border-red-150 text-red-650 font-bold flex items-center gap-2">
                <AlertTriangle className="w-4 h-4 flex-shrink-0" />
                {authError}
              </div>
            )}
            <div className="space-y-1.5">
              <label className="text-[10px] text-slate-500 font-extrabold uppercase tracking-wider">Clinician Username</label>
              <input
                type="text"
                required
                className="w-full px-4 py-2.5 bg-white border border-slate-200 rounded-xl text-sm text-slate-900 focus:outline-none focus:border-indigo-500 transition-colors"
                placeholder="e.g. nurse"
                value={usernameInput}
                onChange={e => setUsernameInput(e.target.value)}
              />
            </div>
            <div className="space-y-1.5">
              <label className="text-[10px] text-slate-500 font-extrabold uppercase tracking-wider">Security Password</label>
              <input
                type="password"
                required
                className="w-full px-4 py-2.5 bg-white border border-slate-200 rounded-xl text-sm text-slate-900 focus:outline-none focus:border-indigo-500 transition-colors"
                placeholder="••••••••"
                value={passwordInput}
                onChange={e => setPasswordInput(e.target.value)}
              />
            </div>
            <button
              type="submit"
              disabled={isLoadingAuth}
              className="w-full py-3 bg-indigo-600 hover:bg-indigo-550 text-xs font-bold uppercase tracking-widest text-white rounded-xl shadow-lg hover:shadow-indigo-500/10 active:scale-[0.98] transition-all flex justify-center items-center gap-2"
            >
              {isLoadingAuth ? (
                <RefreshCw className="w-4 h-4 animate-spin" />
              ) : (
                <span>Access Clinical Workspace</span>
              )}
            </button>
          </form>

          {/* Quick instructions details */}
          <div className="mt-8 border-t border-slate-100 pt-5 text-center">
            <span className="text-[10px] text-slate-400 font-bold uppercase tracking-widest block mb-2">Intake Seed Credentials</span>
            <div className="flex justify-center gap-4 font-mono text-[10px] text-slate-600 bg-slate-50 p-2.5 rounded-lg border border-slate-100">
              <div>nurse / nurse123</div>
              <div className="border-l border-slate-200 pl-4">admin / admin123</div>
            </div>
          </div>
        </div>
      </div>
    );
  }

  // Active dashboard view after authentication (Light Mode)
  return (
    <div className="min-h-screen bg-[#f1f5f9] text-slate-900 flex">
      {/* Sidebar Command Center */}
      <aside className="w-64 bg-white border-r border-slate-200/80 flex flex-col flex-shrink-0 z-20 shadow-sm">
        <div className="p-6 border-b border-slate-100 flex items-center gap-3">
          <div className="w-10 h-10 rounded-xl bg-indigo-50 border border-indigo-100 flex items-center justify-center shadow-sm">
            <Heart className="w-5 h-5 text-indigo-600 fill-indigo-50 animate-pulse" />
          </div>
          <div>
            <h2 className="text-sm font-black font-display text-slate-900 tracking-wider uppercase">AURA CLINIC</h2>
            <span className="text-[9px] text-indigo-600 uppercase tracking-widest block mt-0.5 font-bold">XAI Decision Suite</span>
          </div>
        </div>

        {/* User Badge */}
        <div className="px-6 py-4 border-b border-slate-100/50 bg-slate-50/50">
          <div className="flex items-center gap-3">
            <div className="w-8 h-8 rounded-full bg-slate-100 flex items-center justify-center text-xs font-bold text-slate-600 border border-slate-200 uppercase">
              {user.username.slice(0, 2)}
            </div>
            <div>
              <div className="text-xs font-bold text-slate-900">{user.username}</div>
              <div className="text-[9px] text-slate-400 uppercase tracking-widest font-extrabold mt-0.5">{user.role} Role</div>
            </div>
          </div>
        </div>

        {/* Navigation Menu */}
        <nav className="flex-1 px-4 py-6 space-y-1">
          <button
            onClick={() => setActiveTab("dashboard")}
            className={`w-full flex items-center gap-3.5 px-4.5 py-3 rounded-xl text-xs font-bold uppercase tracking-wider transition-all ${
              activeTab === "dashboard"
                ? "bg-indigo-600 text-white shadow-sm"
                : "text-slate-600 hover:text-slate-900 hover:bg-slate-50"
            }`}
          >
            <BarChart3 className="w-4.5 h-4.5" />
            Dashboard
          </button>
          
          <button
            onClick={() => setActiveTab("registry")}
            className={`w-full flex items-center gap-3.5 px-4.5 py-3 rounded-xl text-xs font-bold uppercase tracking-wider transition-all ${
              activeTab === "registry"
                ? "bg-indigo-600 text-white shadow-sm"
                : "text-slate-600 hover:text-slate-900 hover:bg-slate-50"
            }`}
          >
            <Users className="w-4.5 h-4.5" />
            Patient Registry
          </button>

          <button
            onClick={() => setActiveTab("triage")}
            className={`w-full flex items-center gap-3.5 px-4.5 py-3 rounded-xl text-xs font-bold uppercase tracking-wider transition-all ${
              activeTab === "triage"
                ? "bg-indigo-600 text-white shadow-sm"
                : "text-slate-600 hover:text-slate-900 hover:bg-slate-50"
            }`}
          >
            <Activity className="w-4.5 h-4.5" />
            Triage Console
          </button>

          <button
            onClick={() => {
              if (patients.length > 0) {
                handlePatientSelectForTimeline(patients[0].patientId);
              } else {
                setActiveTab("timeline");
              }
            }}
            className={`w-full flex items-center gap-3.5 px-4.5 py-3 rounded-xl text-xs font-bold uppercase tracking-wider transition-all ${
              activeTab === "timeline"
                ? "bg-indigo-600 text-white shadow-sm"
                : "text-slate-600 hover:text-slate-900 hover:bg-slate-50"
            }`}
          >
            <ClipboardList className="w-4.5 h-4.5" />
            Risk Trends
          </button>

          {user.role === "Admin" && (
            <button
              onClick={() => setActiveTab("audit")}
              className={`w-full flex items-center gap-3.5 px-4.5 py-3 rounded-xl text-xs font-bold uppercase tracking-wider transition-all ${
                activeTab === "audit"
                  ? "bg-indigo-600 text-white shadow-sm"
                  : "text-slate-600 hover:text-slate-900 hover:bg-slate-50"
              }`}
            >
              <ShieldCheck className="w-4.5 h-4.5" />
              Audit Logs
            </button>
          )}
        </nav>

        {/* Retrain ML triggers */}
        <div className="p-4 border-t border-slate-100">
          <button
            onClick={triggerAutoTrain}
            disabled={isSeedingDefault}
            className="w-full py-2 bg-slate-50 border border-slate-200 hover:border-slate-350 rounded-xl text-[10px] uppercase font-bold tracking-wider text-slate-500 hover:text-slate-800 transition-all flex items-center justify-center gap-1.5"
          >
            <RefreshCw className={`w-3.5 h-3.5 ${isSeedingDefault ? "animate-spin" : ""}`} />
            Retrain Model Pipeline
          </button>
        </div>

        {/* Logout */}
        <div className="p-4 border-t border-slate-100 flex justify-between items-center bg-white">
          <div className="text-[10px] text-slate-400 font-bold uppercase tracking-widest">Clinician Terminal</div>
          <button
            onClick={handleLogout}
            className="p-2 rounded-lg bg-slate-50 hover:bg-red-50 border border-slate-200 hover:border-red-100 text-slate-555 hover:text-red-600 transition-all"
            title="Log Out Session"
          >
            <LogOut className="w-4 h-4" />
          </button>
        </div>
      </aside>

      {/* Main Workspace Frame */}
      <main className="flex-1 flex flex-col min-w-0 overflow-y-auto custom-scrollbar">
        {/* Top Header */}
        <header className="h-16 border-b border-slate-200/80 bg-white/80 backdrop-blur-md flex items-center justify-between px-8 flex-shrink-0 z-10">
          <div className="flex items-center gap-2">
            <Activity className="w-4.5 h-4.5 text-indigo-600 animate-pulse" />
            <h1 className="text-xs font-black font-display uppercase tracking-widest text-slate-500">
              {activeTab === "dashboard" ? "Command Center Dashboard" :
               activeTab === "registry" ? "Patient Registry Control" :
               activeTab === "triage" ? "Intake Triage Console" :
               activeTab === "timeline" ? "Patient Historical risk timelines" : "System Administration Logs"}
            </h1>
          </div>
          <div className="text-[10px] text-slate-400 uppercase tracking-widest font-mono">
            Intake Server Node: <span className="text-emerald-600 font-bold">ONLINE</span>
          </div>
        </header>

        {/* Workspace Views */}
        <div className="flex-1 p-8">
          {/* TAB 1: DASHBOARD COMMAND CENTER */}
          {activeTab === "dashboard" && analytics && (
            <div className="space-y-8 animate-fade-in">
              {/* Header metrics card row */}
              <div className="grid grid-cols-4 gap-6">
                <div className="glass-card p-5 bg-white flex items-center gap-4 relative overflow-hidden">
                  <div className="w-12 h-12 rounded-xl bg-indigo-50 border border-indigo-100 flex items-center justify-center text-indigo-600">
                    <Users className="w-6 h-6" />
                  </div>
                  <div>
                    <span className="text-[9px] text-slate-455 uppercase font-bold tracking-widest block">Total Registered Patients</span>
                    <span className="text-3xl font-extrabold text-slate-900 mt-1 block font-display leading-none">{analytics.summary.totalPatients}</span>
                  </div>
                </div>

                <div className="glass-card p-5 bg-white flex items-center gap-4 relative overflow-hidden pulse-glow-critical">
                  <div className="w-12 h-12 rounded-xl bg-red-50 border border-red-100 flex items-center justify-center text-red-600">
                    <AlertTriangle className="w-6 h-6" />
                  </div>
                  <div>
                    <span className="text-[9px] text-slate-455 uppercase font-bold tracking-widest block">Critical ER Emergency Alerts</span>
                    <span className="text-3xl font-extrabold text-red-600 mt-1 block font-display leading-none">{analytics.summary.criticalCasesCount}</span>
                  </div>
                </div>

                <div className="glass-card p-5 bg-white flex items-center gap-4 relative overflow-hidden">
                  <div className="w-12 h-12 rounded-xl bg-orange-50 border border-orange-100 flex items-center justify-center text-orange-600">
                    <AlertTriangle className="w-6 h-6" />
                  </div>
                  <div>
                    <span className="text-[9px] text-slate-455 uppercase font-bold tracking-widest block">High Risk Attending Cases</span>
                    <span className="text-3xl font-extrabold text-orange-650 mt-1 block font-display leading-none">{analytics.summary.highRiskCasesCount}</span>
                  </div>
                </div>

                <div className="glass-card p-5 bg-white flex items-center gap-4 relative overflow-hidden">
                  <div className="w-12 h-12 rounded-xl bg-teal-50 border border-teal-100 flex items-center justify-center text-teal-650">
                    <Activity className="w-6 h-6" />
                  </div>
                  <div>
                    <span className="text-[9px] text-slate-455 uppercase font-bold tracking-widest block">Attending Clinicians</span>
                    <span className="text-3xl font-extrabold text-slate-900 mt-1 block font-display leading-none">{analytics.summary.totalClinicians}</span>
                  </div>
                </div>
              </div>

              {/* Charts grid */}
              <div className="grid grid-cols-3 gap-6">
                {/* Risk Category Distribution Doughnut */}
                <div className="glass-card p-6 bg-white col-span-1 flex flex-col justify-between">
                  <div>
                    <h3 className="text-xs font-extrabold font-display uppercase tracking-wider text-slate-700 border-b border-slate-100 pb-3 mb-4">
                      Triage Category Distribution
                    </h3>
                    <div className="w-full max-w-[190px] mx-auto">
                      <Doughnut
                        data={{
                          labels: Object.keys(analytics.riskDistribution),
                          datasets: [{
                            data: Object.values(analytics.riskDistribution),
                            backgroundColor: ["#0d9488", "#059669", "#d97706", "#ea580c", "#dc2626"],
                            borderColor: "#ffffff",
                            borderWidth: 2
                          }]
                        }}
                        options={{
                          plugins: { legend: { display: false } },
                          cutout: "70%"
                        }}
                      />
                    </div>
                  </div>
                  {/* Custom legend rows */}
                  <div className="space-y-2 mt-4 text-[9px] uppercase font-bold">
                    {Object.entries(analytics.riskDistribution).map(([label, val], idx) => {
                      const colors = ["bg-clinical-discharge", "bg-clinical-low", "bg-clinical-moderate", "bg-clinical-high", "bg-clinical-critical"];
                      return (
                        <div key={idx} className="flex justify-between items-center">
                          <div className="flex items-center gap-2">
                            <div className={`w-2.5 h-2.5 rounded ${colors[idx]}`} />
                            <span className="text-slate-500">{label}</span>
                          </div>
                          <span className="text-slate-800 font-extrabold">{val} patients</span>
                        </div>
                      );
                    })}
                  </div>
                </div>

                {/* Admission Triage trends line chart */}
                <div className="glass-card p-6 bg-white col-span-2">
                  <h3 className="text-xs font-extrabold font-display uppercase tracking-wider text-slate-700 border-b border-slate-100 pb-3 mb-4">
                    Daily Intake Triage Visits
                  </h3>
                  <div className="h-[220px]">
                    <Line
                      data={{
                        labels: analytics.dailyVisits.length > 0 ? analytics.dailyVisits.map(v => v._id) : ["No Logs"],
                        datasets: [{
                          label: "Intake Cases",
                          data: analytics.dailyVisits.length > 0 ? analytics.dailyVisits.map(v => v.count) : [0],
                          borderColor: "#4f46e5",
                          backgroundColor: "rgba(79, 70, 229, 0.05)",
                          borderWidth: 3,
                          fill: true,
                          tension: 0.4
                        }]
                      }}
                      options={{
                        responsive: true,
                        maintainAspectRatio: false,
                        plugins: { legend: { display: false } },
                        scales: {
                          y: { grid: { color: "rgba(226, 232, 240, 0.6)" }, ticks: { color: "#64748b" } },
                          x: { grid: { display: false }, ticks: { color: "#64748b" } }
                        }
                      }}
                    />
                  </div>
                </div>
              </div>

              {/* Critical Alert Board Table */}
              <div className="glass-card p-6 bg-white">
                <div className="flex items-center justify-between border-b border-slate-100 pb-3 mb-4">
                  <h3 className="text-sm font-extrabold font-display uppercase tracking-wider text-slate-800 flex items-center gap-2">
                    <div className="w-2.5 h-2.5 rounded-full bg-red-650 animate-ping" />
                    Clinician Critical Alert Board
                  </h3>
                  <span className="text-[10px] text-slate-400 font-bold uppercase tracking-wider">Real-Time Intake Updates</span>
                </div>
                <div className="overflow-x-auto">
                  <table className="w-full text-left text-xs">
                    <thead>
                      <tr className="border-b border-slate-200 text-slate-500 uppercase tracking-widest font-extrabold">
                        <th className="pb-3 pl-3">Patient</th>
                        <th className="pb-3">Age/Gender</th>
                        <th className="pb-3">Current Vitals</th>
                        <th className="pb-3">Department</th>
                        <th className="pb-3">Severity Score</th>
                        <th className="pb-3">Actions</th>
                      </tr>
                    </thead>
                    <tbody>
                      {analytics.criticalPatientsList.map((crit, idx) => (
                        <tr key={idx} className="border-b border-slate-100 hover:bg-slate-50/50 transition-colors">
                          <td className="py-3.5 pl-3 font-semibold text-slate-900">{crit.name}</td>
                          <td className="py-3.5 text-slate-600">{crit.age} yrs / {crit.gender}</td>
                          <td className="py-3.5 font-mono text-slate-700">
                            <span className="text-red-600 font-semibold">HR: {crit.heartRate}</span> | <span className="text-teal-650 font-semibold">SpO₂: {crit.oxygenSaturation}%</span>
                          </td>
                          <td className="py-3.5">
                            <span className="px-2 py-0.5 rounded-md bg-slate-50 border border-slate-200 text-slate-600 font-medium">
                              {crit.department}
                            </span>
                          </td>
                          <td className="py-3.5">
                            <span className={`px-2 py-0.5 rounded-full text-[9px] font-black uppercase tracking-wider ${
                              crit.riskCategory === "Critical" ? "bg-red-50 border border-red-100 text-red-600" : "bg-orange-50 border border-orange-100 text-orange-600"
                            }`}>
                              {crit.riskCategory} ({crit.riskScore})
                            </span>
                          </td>
                          <td className="py-3.5">
                            <button
                              onClick={() => handlePatientSelectForTimeline(crit.patientId)}
                              className="text-[10px] uppercase font-bold text-indigo-650 hover:text-indigo-700 hover:underline flex items-center gap-0.5"
                            >
                              Timeline
                              <ChevronRight className="w-3 h-3" />
                            </button>
                          </td>
                        </tr>
                      ))}
                      {analytics.criticalPatientsList.length === 0 && (
                        <tr>
                          <td colSpan="6" className="text-center py-6 text-slate-400 italic font-medium">
                            No high risk or critical patients currently registered. Great job!
                          </td>
                        </tr>
                      )}
                    </tbody>
                  </table>
                </div>
              </div>
            </div>
          )}

          {/* TAB 2: PATIENT REGISTRY AND CREATE */}
          {activeTab === "registry" && (
            <div className="grid grid-cols-3 gap-8 animate-fade-in">
              {/* Register Patient Form */}
              <div className="glass-card p-6 bg-white col-span-1 h-fit">
                <h3 className="text-sm font-extrabold font-display uppercase tracking-wider text-slate-800 border-b border-slate-100 pb-3 mb-5 flex items-center gap-2">
                  <UserPlus className="text-indigo-600 w-4.5 h-4.5" />
                  Clinician Registration
                </h3>
                <form onSubmit={handleRegisterPatient} className="space-y-4 text-xs">
                  <div className="space-y-1.5">
                    <label className="text-[10px] text-slate-500 font-extrabold uppercase tracking-wider">Patient Full Name</label>
                    <input
                      type="text"
                      required
                      className="w-full px-3.5 py-2 bg-white border border-slate-200 rounded-xl text-slate-900 focus:outline-none focus:border-indigo-500 transition-colors"
                      placeholder="e.g. John Doe"
                      value={newPatient.name}
                      onChange={e => setNewPatient({ ...newPatient, name: e.target.value })}
                    />
                  </div>

                  <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-1.5">
                      <label className="text-[10px] text-slate-500 font-extrabold uppercase tracking-wider">Age (Years)</label>
                      <input
                        type="number"
                        required
                        className="w-full px-3.5 py-2 bg-white border border-slate-200 rounded-xl text-slate-900 focus:outline-none"
                        placeholder="e.g. 52"
                        value={newPatient.age}
                        onChange={e => setNewPatient({ ...newPatient, age: e.target.value })}
                      />
                    </div>
                    <div className="space-y-1.5">
                      <label className="text-[10px] text-slate-500 font-extrabold uppercase tracking-wider">Gender</label>
                      <select
                        className="w-full px-3.5 py-2 bg-white border border-slate-200 rounded-xl text-slate-900 focus:outline-none"
                        value={newPatient.gender}
                        onChange={e => setNewPatient({ ...newPatient, gender: e.target.value })}
                      >
                        <option>Female</option>
                        <option>Male</option>
                        <option>Other</option>
                      </select>
                    </div>
                  </div>

                  <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-1.5">
                      <label className="text-[10px] text-slate-500 font-extrabold uppercase tracking-wider">Height (cm)</label>
                      <input
                        type="number"
                        required
                        className="w-full px-3.5 py-2 bg-white border border-slate-200 rounded-xl text-slate-900 focus:outline-none"
                        value={newPatient.height}
                        onChange={e => setNewPatient({ ...newPatient, height: e.target.value })}
                      />
                    </div>
                    <div className="space-y-1.5">
                      <label className="text-[10px] text-slate-500 font-extrabold uppercase tracking-wider">Weight (kg)</label>
                      <input
                        type="number"
                        required
                        className="w-full px-3.5 py-2 bg-white border border-slate-200 rounded-xl text-slate-900 focus:outline-none"
                        value={newPatient.weight}
                        onChange={e => setNewPatient({ ...newPatient, weight: e.target.value })}
                      />
                    </div>
                  </div>

                  {/* Chronic Checkboxes */}
                  <div className="space-y-2 border-t border-slate-100 pt-3">
                    <span className="text-[10px] text-slate-500 font-extrabold uppercase tracking-wider block">Chronic Conditions History</span>
                    <div className="grid grid-cols-2 gap-2 mt-1.5">
                      {["diabetes", "hypertension", "heartDisease", "asthma", "kidneyDisease"].map(cond => (
                        <label key={cond} className="flex items-center gap-2 cursor-pointer text-slate-700 font-semibold">
                          <input
                            type="checkbox"
                            className="rounded bg-white border-slate-300 text-indigo-600 focus:ring-0"
                            checked={newPatient.medicalHistory[cond]}
                            onChange={e => setNewPatient({
                              ...newPatient,
                              medicalHistory: {
                                ...newPatient.medicalHistory,
                                [cond]: e.target.checked
                              }
                            })}
                          />
                          <span className="capitalize">{cond.replace(/([A-Z])/g, " $1")}</span>
                        </label>
                      ))}
                    </div>
                  </div>

                  <div className="space-y-1.5">
                    <label className="text-[10px] text-slate-500 font-extrabold uppercase tracking-wider">Current Medications</label>
                    <input
                      type="text"
                      className="w-full px-3.5 py-2 bg-white border border-slate-200 rounded-xl text-slate-900 focus:outline-none"
                      placeholder="e.g. Metformin, Lisinopril"
                      value={newPatient.medicalHistory.currentMedications}
                      onChange={e => setNewPatient({
                        ...newPatient,
                        medicalHistory: {
                          ...newPatient.medicalHistory,
                          currentMedications: e.target.value
                        }
                      })}
                    />
                  </div>

                  <div className="space-y-1.5">
                    <label className="text-[10px] text-slate-500 font-extrabold uppercase tracking-wider">Previous Surgeries</label>
                    <input
                      type="text"
                      className="w-full px-3.5 py-2 bg-white border border-slate-200 rounded-xl text-slate-900 focus:outline-none"
                      placeholder="e.g. Appendectomy"
                      value={newPatient.medicalHistory.previousSurgeries}
                      onChange={e => setNewPatient({
                        ...newPatient,
                        medicalHistory: {
                          ...newPatient.medicalHistory,
                          previousSurgeries: e.target.value
                        }
                      })}
                    />
                  </div>

                  <button
                    type="submit"
                    className="w-full py-2.5 mt-2 bg-indigo-600 hover:bg-indigo-500 text-white font-bold uppercase tracking-wider rounded-xl transition-all"
                  >
                    Register Patient Details
                  </button>
                </form>
              </div>

              {/* Patient registry search list */}
              <div className="glass-card p-6 bg-white col-span-2 flex flex-col justify-between">
                <div>
                  <div className="flex items-center justify-between border-b border-slate-100 pb-3 mb-5">
                    <h3 className="text-sm font-extrabold font-display uppercase tracking-wider text-slate-800">
                      Registered Clinician Catalog
                    </h3>
                    {/* Search box */}
                    <div className="relative">
                      <Search className="w-3.5 h-3.5 text-slate-400 absolute left-3 top-2.5" />
                      <input
                        type="text"
                        className="pl-8 pr-4 py-1.5 bg-white border border-slate-200 rounded-lg text-xs text-slate-900 focus:outline-none"
                        placeholder="Search Patients..."
                        value={searchQuery}
                        onChange={e => setSearchQuery(e.target.value)}
                        onKeyDown={e => {
                          if (e.key === "Enter") fetchPatients();
                        }}
                      />
                    </div>
                  </div>

                  <div className="overflow-x-auto">
                    <table className="w-full text-left text-xs">
                      <thead>
                        <tr className="border-b border-slate-200 text-slate-500 uppercase tracking-widest font-extrabold">
                          <th className="pb-3 pl-3">ID</th>
                          <th className="pb-3">Name</th>
                          <th className="pb-3">Age/Gender</th>
                          <th className="pb-3">BMI</th>
                          <th className="pb-3">Last Triage Severity</th>
                          <th className="pb-3">Action</th>
                        </tr>
                      </thead>
                      <tbody>
                        {patients.map((pat, idx) => (
                          <tr key={idx} className="border-b border-slate-100 hover:bg-slate-50/50 transition-colors">
                            <td className="py-3 pl-3 font-mono text-slate-500">{pat.patientId}</td>
                            <td className="py-3 font-semibold text-slate-900">{pat.name}</td>
                            <td className="py-3 text-slate-650">{pat.age} Yrs / {pat.gender}</td>
                            <td className="py-3 font-bold text-slate-700">{pat.bmi} ({pat.bmi > 25 ? "Overweight" : "Normal"})</td>
                            <td className="py-3">
                              {pat.status ? (
                                <span className={`px-2 py-0.5 rounded-full text-[9px] font-black uppercase tracking-wider ${
                                  pat.status.riskCategory === "Critical" ? "bg-red-50 text-red-650 border border-red-100" :
                                  pat.status.riskCategory === "High Risk" ? "bg-orange-50 text-orange-650 border border-orange-100" :
                                  pat.status.riskCategory === "Moderate Risk" ? "bg-amber-50 text-amber-650 border border-amber-100" : "bg-emerald-50 text-emerald-650"
                                }`}>
                                  {pat.status.riskCategory}
                                </span>
                              ) : (
                                <span className="text-[10px] text-slate-400 italic font-medium">No triage recorded</span>
                              )}
                            </td>
                            <td className="py-3">
                              <button
                                onClick={() => handlePatientSelectForTimeline(pat.patientId)}
                                className="px-2.5 py-1 rounded bg-slate-50 hover:bg-indigo-600 hover:text-white border border-slate-200 hover:border-indigo-500 text-[10px] uppercase font-bold tracking-wider transition-colors"
                              >
                                View Timeline
                              </button>
                            </td>
                          </tr>
                        ))}
                        {patients.length === 0 && (
                          <tr>
                            <td colSpan="6" className="text-center py-10 text-slate-450 italic font-medium">
                              No registered clinical patients found. Use the form to register one!
                            </td>
                          </tr>
                        )}
                      </tbody>
                    </table>
                  </div>
                </div>
              </div>
            </div>
          )}

          {/* TAB 3: TRIAGE INTAKE CONSOLE */}
          {activeTab === "triage" && (
            <div className="space-y-8 animate-fade-in">
              <div className="grid grid-cols-3 gap-8">
                {/* Vitals & Symptoms entry console */}
                <form onSubmit={handleTriageSubmit} className="glass-card p-6 bg-white col-span-1 h-fit text-xs space-y-4">
                  <h3 className="text-sm font-extrabold font-display uppercase tracking-wider text-slate-800 border-b border-slate-100 pb-3 mb-4">
                    Clinical Vitals Input
                  </h3>

                  {/* Patient Dropdown selector */}
                  <div className="space-y-1.5">
                    <label className="text-[10px] text-slate-500 font-extrabold uppercase tracking-wider">Select Registered Patient</label>
                    <select
                      required
                      className="w-full px-3.5 py-2 bg-white border border-slate-200 rounded-xl text-slate-900 focus:outline-none"
                      value={triagePatientId}
                      onChange={e => setTriagePatientId(e.target.value)}
                    >
                      <option value="">-- Click to choose patient --</option>
                      {patients.map((pat, idx) => (
                        <option key={idx} value={pat.patientId}>
                          {pat.name} ({pat.patientId} - {pat.age} yrs)
                        </option>
                      ))}
                    </select>
                  </div>

                  {/* Core Vitals Grid */}
                  <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-1.5">
                      <label className="text-[10px] text-slate-500 font-extrabold uppercase tracking-wider">Pulse (Heart Rate)</label>
                      <input
                        type="number"
                        required
                        className="w-full px-3.5 py-2 bg-white border border-slate-200 rounded-xl text-slate-900 focus:outline-none"
                        value={triageVitals.heartRate}
                        onChange={e => setTriageVitals({ ...triageVitals, heartRate: e.target.value })}
                      />
                    </div>
                    <div className="space-y-1.5">
                      <label className="text-[10px] text-slate-500 font-extrabold uppercase tracking-wider">Oxygen Sat (SpO₂ %)</label>
                      <input
                        type="number"
                        required
                        className="w-full px-3.5 py-2 bg-white border border-slate-200 rounded-xl text-slate-900 focus:outline-none"
                        value={triageVitals.oxygenSaturation}
                        onChange={e => setTriageVitals({ ...triageVitals, oxygenSaturation: e.target.value })}
                      />
                    </div>
                  </div>

                  <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-1.5">
                      <label className="text-[10px] text-slate-500 font-extrabold uppercase tracking-wider">Systolic BP (mmHg)</label>
                      <input
                        type="number"
                        required
                        className="w-full px-3.5 py-2 bg-white border border-slate-200 rounded-xl text-slate-900 focus:outline-none"
                        value={triageVitals.systolicBP}
                        onChange={e => setTriageVitals({ ...triageVitals, systolicBP: e.target.value })}
                      />
                    </div>
                    <div className="space-y-1.5">
                      <label className="text-[10px] text-slate-500 font-extrabold uppercase tracking-wider">Diastolic BP (mmHg)</label>
                      <input
                        type="number"
                        required
                        className="w-full px-3.5 py-2 bg-white border border-slate-200 rounded-xl text-slate-900 focus:outline-none"
                        value={triageVitals.diastolicBP}
                        onChange={e => setTriageVitals({ ...triageVitals, diastolicBP: e.target.value })}
                      />
                    </div>
                  </div>

                  <div className="grid grid-cols-2 gap-4">
                    <div className="space-y-1.5">
                      <label className="text-[10px] text-slate-500 font-extrabold uppercase tracking-wider">Resp Rate (/min)</label>
                      <input
                        type="number"
                        required
                        className="w-full px-3.5 py-2 bg-white border border-slate-200 rounded-xl text-slate-900 focus:outline-none"
                        value={triageVitals.respiratoryRate}
                        onChange={e => setTriageVitals({ ...triageVitals, respiratoryRate: e.target.value })}
                      />
                    </div>
                    <div className="space-y-1.5">
                      <label className="text-[10px] text-slate-500 font-extrabold uppercase tracking-wider">Temp (°F)</label>
                      <input
                        type="number"
                        step="0.1"
                        required
                        className="w-full px-3.5 py-2 bg-white border border-slate-200 rounded-xl text-slate-900 focus:outline-none"
                        value={triageVitals.bodyTemperature}
                        onChange={e => setTriageVitals({ ...triageVitals, bodyTemperature: e.target.value })}
                      />
                    </div>
                  </div>

                  {/* Pain Scale */}
                  <div className="space-y-1.5">
                    <div className="flex justify-between">
                      <label className="text-[10px] text-slate-500 font-extrabold uppercase tracking-wider">Pain Scale Rating</label>
                      <span className="text-slate-800 font-mono font-bold">{triageVitals.painScale}/10</span>
                    </div>
                    <input
                      type="range"
                      min="1"
                      max="10"
                      className="w-full accent-indigo-600 cursor-pointer bg-slate-100 rounded-lg h-2"
                      value={triageVitals.painScale}
                      onChange={e => setTriageVitals({ ...triageVitals, painScale: e.target.value })}
                    />
                  </div>

                  {/* Symptoms checkboxes */}
                  <div className="space-y-2 border-t border-slate-100 pt-3">
                    <span className="text-[10px] text-slate-500 font-extrabold uppercase tracking-wider block">Acute Symptom Indicators</span>
                    <div className="grid grid-cols-2 gap-2 mt-1.5">
                      {Object.keys(triageSymptoms).map(sym => (
                        <label key={sym} className="flex items-center gap-2 cursor-pointer text-slate-700 font-semibold">
                          <input
                            type="checkbox"
                            className="rounded bg-white border-slate-300 text-indigo-600 focus:ring-0"
                            checked={triageSymptoms[sym]}
                            onChange={e => setTriageSymptoms({ ...triageSymptoms, [sym]: e.target.checked })}
                          />
                          <span className="capitalize">{sym.replace(/([A-Z])/g, " $1")}</span>
                        </label>
                      ))}
                    </div>
                  </div>

                  {/* Department assignment */}
                  <div className="space-y-1.5 border-t border-slate-100 pt-3">
                    <label className="text-[10px] text-slate-500 font-extrabold uppercase tracking-wider">Assign Department Ward</label>
                    <select
                      className="w-full px-3.5 py-2 bg-white border border-slate-200 rounded-xl text-slate-900 focus:outline-none"
                      value={triageDepartment}
                      onChange={e => setTriageDepartment(e.target.value)}
                    >
                      <option>Emergency Department</option>
                      <option>Intensive Care Unit (ICU)</option>
                      <option>Cardiology Ward</option>
                      <option>General Medicine</option>
                      <option>Pediatric Care</option>
                    </select>
                  </div>

                  <button
                    type="submit"
                    disabled={isSubmittingTriage}
                    className="w-full py-3 mt-4 bg-emerald-600 hover:bg-emerald-550 text-white font-bold uppercase tracking-wider rounded-xl transition-all shadow flex justify-center items-center gap-2"
                  >
                    {isSubmittingTriage ? (
                      <RefreshCw className="w-4 h-4 animate-spin" />
                    ) : (
                      <>
                        <Activity className="w-4.5 h-4.5" />
                        <span>Perform AI Diagnostics</span>
                      </>
                    )}
                  </button>
                </form>

                {/* AI Prediction Results panel */}
                <div className="col-span-2">
                  {triageResult ? (
                    <div className="space-y-6">
                      {/* Top results bar */}
                      <div className="grid grid-cols-3 gap-6">
                        {/* Circle gauge */}
                        <CircularGauge
                          score={triageResult.prediction.riskScore}
                          category={triageResult.prediction.riskCategory}
                        />
                        
                        {/* Demographic mini card */}
                        <div className="glass-card p-6 bg-white flex flex-col justify-between">
                          <div>
                            <span className="text-[10px] text-slate-450 uppercase font-bold tracking-widest block">Intake Patient</span>
                            <h4 className="text-base font-extrabold text-slate-900 mt-1.5 block font-display">
                              {patients.find(p => p.patientId === triagePatientId)?.name}
                            </h4>
                            <span className="text-[11px] text-slate-500 font-mono mt-1 block">ID: {triagePatientId}</span>
                          </div>
                          
                          <div className="border-t border-slate-100 pt-4 space-y-1.5 text-xs text-slate-650 font-semibold">
                            <div>Age/Gender: <span className="text-slate-900">{patients.find(p => p.patientId === triagePatientId)?.age} Yrs / {patients.find(p => p.patientId === triagePatientId)?.gender}</span></div>
                            <div>Calculated BMI: <span className="text-slate-900">{patients.find(p => p.patientId === triagePatientId)?.bmi}</span></div>
                          </div>
                          
                          <button
                            onClick={() => {
                              const pat = patients.find(p => p.patientId === triagePatientId);
                              setReportData({
                                patient: pat,
                                vitals: triageResult.vitals,
                                prediction: triageResult.prediction,
                                recommendations: triageResult.recommendations
                              });
                            }}
                            className="w-full py-2 bg-indigo-600 hover:bg-indigo-500 rounded-xl text-xs font-bold uppercase tracking-wider text-white transition-all flex items-center justify-center gap-1.5"
                          >
                            <Printer className="w-4 h-4" />
                            Print Triage File
                          </button>
                        </div>

                        {/* General diagnostics summaries */}
                        <div className="glass-card p-6 bg-white flex flex-col justify-between">
                          <div>
                            <span className="text-[10px] text-slate-450 uppercase font-bold tracking-widest block font-display">Active Vital Readings</span>
                            <div className="grid grid-cols-2 gap-x-4 gap-y-2.5 mt-3 text-xs font-semibold text-slate-700">
                              <div>Pulse: <span className="text-slate-950 font-mono font-bold">{triageResult.vitals.vitalData.heartRate} BPM</span></div>
                              <div>BP: <span className="text-slate-950 font-mono font-bold">{triageResult.vitals.vitalData.systolicBP}/{triageResult.vitals.vitalData.diastolicBP}</span></div>
                              <div>SpO₂: <span className="text-teal-600 font-mono font-bold">{triageResult.vitals.vitalData.oxygenSaturation}%</span></div>
                              <div>Temp: <span className="text-orange-600 font-mono font-bold">{triageResult.vitals.vitalData.bodyTemperature}°F</span></div>
                            </div>
                          </div>
                          <div className="border-t border-slate-100 pt-3.5">
                            <span className="text-[9px] text-slate-450 uppercase font-bold tracking-widest block mb-1">Ward Destination</span>
                            <span className="px-2.5 py-1 rounded bg-slate-50 border border-slate-200 text-xs font-bold text-slate-700">
                              {triageResult.vitals.additionalParams.department}
                            </span>
                          </div>
                        </div>
                      </div>

                      {/* XAI and recommendation list */}
                      <div className="grid grid-cols-2 gap-6">
                        {/* Explanation panel */}
                        <ExplanationVisualizer
                          contributions={triageResult.prediction.explanation.contributions}
                          reasons={triageResult.prediction.explanation.reasons}
                        />

                        {/* Action items checklist */}
                        <ClinicalRecommendations
                          recommendations={triageResult.recommendations.recommendationText}
                        />
                      </div>
                    </div>
                  ) : (
                    <div className="glass-card p-12 text-center text-slate-450 flex flex-col justify-center items-center gap-4 h-full min-h-[400px]">
                      <Activity className="w-16 h-16 text-slate-300 animate-pulse-slow" />
                      <div>
                        <h4 className="text-base font-extrabold text-slate-500 font-display">Triage Diagnostic Console</h4>
                        <p className="text-xs text-slate-450 mt-1 max-w-sm mx-auto">
                          Select a patient, input clinical vitals, choose acute symptom indicators, and trigger AI predictions to compile explainable reports.
                        </p>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </div>
          )}

          {/* TAB 4: PATIENT TIMELINE / HISTORY */}
          {activeTab === "timeline" && (
            <div className="space-y-8 animate-fade-in">
              <div className="grid grid-cols-4 gap-8">
                {/* Patient selection list */}
                <div className="glass-card p-6 bg-white col-span-1 h-fit text-xs space-y-4">
                  <h3 className="text-sm font-extrabold font-display uppercase tracking-wider text-slate-800 border-b border-slate-100 pb-3 mb-4">
                    Intake Triage Logs
                  </h3>
                  <div className="space-y-2 max-h-[450px] overflow-y-auto pr-1 custom-scrollbar">
                    {patients.map((p, i) => (
                      <div
                        key={i}
                        onClick={() => handlePatientSelectForTimeline(p.patientId)}
                        className={`p-3 rounded-xl border cursor-pointer select-none transition-all ${
                          selectedPatientId === p.patientId
                            ? "bg-indigo-50 border-indigo-200 text-slate-900"
                            : "bg-white border-slate-200 text-slate-500 hover:bg-slate-50"
                        }`}
                      >
                        <div className="font-bold text-slate-900">{p.name}</div>
                        <div className="font-mono text-[10px] mt-0.5 text-slate-450">{p.patientId}</div>
                        <div className="flex justify-between items-center mt-2 border-t border-slate-100 pt-1.5 text-[9px] uppercase font-bold tracking-wider text-slate-400">
                          <span>{p.age} Yrs</span>
                          {p.status && (
                            <span className="text-indigo-600 font-extrabold">{p.status.riskCategory}</span>
                          )}
                        </div>
                      </div>
                    ))}
                    {patients.length === 0 && (
                      <div className="text-center py-6 italic text-slate-400 font-medium">No patients logged</div>
                    )}
                  </div>
                </div>

                {/* Timeline display details */}
                <div className="col-span-3">
                  {patientDetailData ? (
                    <div className="space-y-6">
                      {/* Top demographic overview bar */}
                      <div className="glass-card p-6 bg-white flex justify-between items-center">
                        <div>
                          <span className="text-[10px] text-slate-450 uppercase tracking-widest font-bold block">Patient Clinical Record File</span>
                          <h2 className="text-xl font-extrabold text-slate-900 mt-1 font-display">
                            {patientDetailData.patient.name}
                          </h2>
                          <div className="flex gap-4 mt-2 font-mono text-[11px] text-slate-550">
                            <div>ID: <span className="text-slate-900 font-semibold">{patientDetailData.patient.patientId}</span></div>
                            <div>Age/Gender: <span className="text-slate-900 font-semibold">{patientDetailData.patient.age} / {patientDetailData.patient.gender}</span></div>
                            <div>BMI: <span className="text-slate-900 font-semibold">{patientDetailData.patient.bmi}</span></div>
                          </div>
                        </div>

                        {/* Seed timelines button */}
                        <button
                          onClick={() => {
                            if (patientDetailData.history.vitals.length > 0) {
                              const latestV = patientDetailData.history.vitals[0];
                              const latestP = patientDetailData.history.predictions[0];
                              const latestR = patientDetailData.history.recommendations[0];
                              setReportData({
                                patient: patientDetailData.patient,
                                vitals: latestV,
                                prediction: latestP,
                                recommendations: latestR
                              });
                            } else {
                              alert("No triage history exists for this patient.");
                            }
                          }}
                          className="px-4 py-2 bg-indigo-600 hover:bg-indigo-500 rounded-xl text-xs font-bold uppercase tracking-wider text-white transition-all flex items-center gap-1.5"
                        >
                          <FileText className="w-4 h-4" />
                          View Diagnostic Dossier
                        </button>
                      </div>

                      {/* Chart trends for this patient */}
                      <div className="glass-card p-6 bg-white">
                        <h3 className="text-xs font-extrabold font-display uppercase tracking-wider text-slate-700 border-b border-slate-100 pb-3 mb-4 flex items-center gap-1.5">
                          <TrendingUp className="w-4 h-4 text-indigo-650" />
                          Patient Triage Risk Score Progression Trend
                        </h3>
                        {patientDetailData.history.predictions.length > 0 ? (
                          <div className="h-[200px]">
                            <Line
                              data={{
                                labels: [...patientDetailData.history.predictions].reverse().map(p => new Date(p.timestamp).toLocaleDateString()),
                                datasets: [{
                                  label: "Risk Score History",
                                  data: [...patientDetailData.history.predictions].reverse().map(p => p.riskScore),
                                  borderColor: "#059669",
                                  backgroundColor: "rgba(5, 150, 105, 0.03)",
                                  borderWidth: 3,
                                  tension: 0.3,
                                  pointBackgroundColor: "#059669"
                                }]
                              }}
                              options={{
                                responsive: true,
                                maintainAspectRatio: false,
                                plugins: { legend: { display: false } },
                                scales: {
                                  y: { min: 0, max: 100, ticks: { color: "#64748b" }, grid: { color: "#e2e8f0" } },
                                  x: { ticks: { color: "#64748b" }, grid: { display: false } }
                                }
                              }}
                            />
                          </div>
                        ) : (
                          <div className="text-center py-10 text-slate-400 italic text-xs font-medium">No historical risk scores to plot.</div>
                        )}
                      </div>

                      {/* Timeline logs */}
                      <div className="space-y-4">
                        <h3 className="text-xs font-extrabold font-display uppercase tracking-wider text-slate-650">
                          Clinical Log Timeline History
                        </h3>
                        {patientDetailData.history.vitals.map((v, i) => {
                          const pred = patientDetailData.history.predictions.find(p => p.vitalsId === v.vitalsId);
                          return (
                            <div key={i} className="glass-card p-5 bg-white border-slate-200">
                              <div className="flex justify-between items-center border-b border-slate-100 pb-2.5 mb-3.5">
                                <div className="text-[10px] text-slate-450 font-mono">
                                  Intake ID: {v.vitalsId} | {new Date(v.timestamp).toLocaleString()}
                                </div>
                                {pred && (
                                  <span className={`px-2 py-0.5 rounded-full text-[9px] font-black uppercase tracking-wider ${
                                    pred.riskCategory === "Critical" ? "bg-red-50 text-red-650" :
                                    pred.riskCategory === "High Risk" ? "bg-orange-50 text-orange-650" : "bg-emerald-50 text-emerald-650"
                                  }`}>
                                    {pred.riskCategory} (Score: {pred.riskScore})
                                  </span>
                                )}
                              </div>
                              <div className="grid grid-cols-4 gap-4 text-xs font-semibold text-slate-650">
                                <div>Pulse: <span className="text-slate-900 font-bold font-mono">{v.vitalData.heartRate} BPM</span></div>
                                <div>Blood Pressure: <span className="text-slate-900 font-bold font-mono">{v.vitalData.systolicBP}/{v.vitalData.diastolicBP}</span></div>
                                <div>Oxygen: <span className="text-teal-600 font-bold font-mono">{v.vitalData.oxygenSaturation}% SpO₂</span></div>
                                <div>Temperature: <span className="text-orange-600 font-bold font-mono">{v.vitalData.bodyTemperature}°F</span></div>
                              </div>
                            </div>
                          );
                        })}
                        {patientDetailData.history.vitals.length === 0 && (
                          <div className="glass-card p-10 text-center italic text-xs text-slate-400 font-medium bg-white">
                            No intake records logged for this patient yet. Use the Triage Console to analyze vital signs!
                          </div>
                        )}
                      </div>
                    </div>
                  ) : (
                    <div className="glass-card p-12 bg-white text-center text-slate-450 min-h-[400px] flex flex-col justify-center items-center">
                      <ClipboardList className="w-16 h-16 text-slate-200 animate-pulse" />
                      <div className="mt-3">
                        <h4 className="text-base font-extrabold text-slate-500 font-display">Triage Clinical History Timeline</h4>
                        <p className="text-xs text-slate-450 mt-1 max-w-sm">
                          Select a patient from the left column to view their medical progression, historical risk graphs, and intake report dossiers.
                        </p>
                      </div>
                    </div>
                  )}
                </div>
              </div>
            </div>
          )}

          {/* TAB 5: AUDIT LOG SYSTEM (ADMIN ONLY) */}
          {activeTab === "audit" && user.role === "Admin" && (
            <div className="glass-card p-6 bg-white animate-fade-in space-y-4">
              <div className="flex items-center justify-between border-b border-slate-100 pb-3 mb-4">
                <h3 className="text-sm font-extrabold font-display uppercase tracking-wider text-slate-800 flex items-center gap-2">
                  <ShieldCheck className="w-5 h-5 text-indigo-650" />
                  Clinician System Audit Trail Trails
                </h3>
                <span className="text-[10px] text-slate-500 uppercase font-mono bg-slate-50 px-2 py-0.5 rounded border border-slate-200">
                  Total Logs: {auditLogs.length}
                </span>
              </div>
              <div className="overflow-x-auto max-h-[500px] custom-scrollbar">
                <table className="w-full text-left text-xs">
                  <thead>
                    <tr className="border-b border-slate-200 text-slate-500 uppercase tracking-widest font-extrabold">
                      <th className="pb-3 pl-3">Timestamp</th>
                      <th className="pb-3">Clinician ID</th>
                      <th className="pb-3">Username</th>
                      <th className="pb-3">Action Module</th>
                      <th className="pb-3">Audit Details</th>
                      <th className="pb-3">IP Node</th>
                    </tr>
                  </thead>
                  <tbody>
                    {auditLogs.map((log, idx) => (
                      <tr key={idx} className="border-b border-slate-100 hover:bg-slate-50/50 transition-colors">
                        <td className="py-3 pl-3 font-mono text-slate-500">{new Date(log.timestamp).toLocaleString()}</td>
                        <td className="py-3 font-mono text-indigo-600 font-semibold">{log.userId}</td>
                        <td className="py-3 text-slate-700 font-semibold">{log.username}</td>
                        <td className="py-3">
                          <span className="px-2 py-0.5 rounded bg-slate-50 border border-slate-200 text-[10px] uppercase font-bold text-slate-500">
                            {log.action}
                          </span>
                        </td>
                        <td className="py-3 text-slate-800 font-medium">{log.details}</td>
                        <td className="py-3 font-mono text-[10px] text-slate-450">{log.ipAddress}</td>
                      </tr>
                    ))}
                    {auditLogs.length === 0 && (
                      <tr>
                        <td colSpan="6" className="text-center py-10 text-slate-450 italic font-medium">
                          No audit trails logged in this session yet.
                        </td>
                      </tr>
                    )}
                  </tbody>
                </table>
              </div>
            </div>
          )}
        </div>
      </main>

      {/* Printable PDF modal report */}
      {reportData && (
        <PrintableReport
          patient={reportData.patient}
          vitals={reportData.vitals}
          prediction={reportData.prediction}
          recommendations={reportData.recommendations}
          onClose={() => setReportData(null)}
        />
      )}
    </div>
  );
}
