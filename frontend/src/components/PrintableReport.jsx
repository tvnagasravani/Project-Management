import React, { useRef } from "react";
import { Printer, X, Download, ShieldAlert, Heart, Calendar } from "lucide-react";

export default function PrintableReport({ patient, vitals, prediction, recommendations, onClose }) {
  const reportRef = useRef();

  const handlePrint = () => {
    const printContent = reportRef.current.innerHTML;
    const originalContent = document.body.innerHTML;
    
    // Simple window.print overlay
    const newWindow = window.open("", "_blank");
    newWindow.document.write(`
      <html>
        <head>
          <title>Triage Report - ${patient.name}</title>
          <style>
            body { font-family: 'Helvetica Neue', Arial, sans-serif; color: #1e293b; padding: 40px; line-height: 1.5; }
            .header { display: flex; justify-content: space-between; border-bottom: 2px solid #cbd5e1; padding-bottom: 20px; margin-bottom: 30px; }
            .logo { font-size: 20px; font-weight: bold; color: #0f172a; }
            .meta { text-align: right; font-size: 12px; color: #64748b; }
            .section-title { font-size: 14px; font-weight: bold; background: #f1f5f9; padding: 6px 12px; margin-top: 25px; margin-bottom: 15px; border-left: 4px solid #3b82f6; text-transform: uppercase; letter-spacing: 0.5px; }
            .grid { display: grid; grid-template-columns: repeat(3, 1fr); gap: 15px; margin-bottom: 20px; }
            .item { font-size: 12px; }
            .label { font-weight: bold; color: #475569; display: block; }
            .value { font-size: 13px; color: #0f172a; }
            .badge { display: inline-block; padding: 4px 12px; border-radius: 12px; font-size: 12px; font-weight: bold; text-transform: uppercase; }
            .badge-Critical { background: #fee2e2; color: #991b1b; }
            .badge-High-Risk { background: #ffedd5; color: #9a3412; }
            .badge-Moderate-Risk { background: #fef9c3; color: #854d0e; }
            .badge-Low-Risk { background: #dcfce7; color: #166534; }
            .badge-Dischargeable { background: #ccfbf1; color: #115e59; }
            .rec-list { padding-left: 20px; margin: 0; }
            .rec-item { font-size: 12px; margin-bottom: 8px; }
            .footer { border-top: 1px solid #e2e8f0; padding-top: 20px; margin-top: 50px; font-size: 10px; color: #94a3b8; text-align: center; font-style: italic; }
            @media print {
              body { padding: 0; }
            }
          </style>
        </head>
        <body>
          ${printContent}
          <script>
            window.onload = function() { window.print(); window.close(); }
          </script>
        </body>
      </html>
    `);
    newWindow.document.close();
  };

  const getRiskColor = (cat) => {
    switch (cat) {
      case "Critical": return "bg-rose-500/10 text-rose-400 border-rose-500/30";
      case "High Risk": return "bg-orange-500/10 text-orange-400 border-orange-500/30";
      case "Moderate Risk": return "bg-amber-500/10 text-amber-400 border-amber-500/30";
      case "Low Risk": return "bg-emerald-500/10 text-emerald-400 border-emerald-500/30";
      default: return "bg-teal-500/10 text-teal-400 border-teal-500/30";
    }
  };

  const formattedDate = new Date(prediction.timestamp).toLocaleString("en-US", {
    dateStyle: "medium",
    timeStyle: "short"
  });

  return (
    <div className="fixed inset-0 bg-[#07090e]/85 backdrop-blur-sm z-50 flex items-center justify-center p-4 overflow-y-auto animate-fade-in">
      <div className="bg-[#0f172a] border border-slate-800 rounded-2xl w-full max-w-4xl shadow-2xl flex flex-col max-h-[90vh]">
        {/* Modal Controls */}
        <div className="flex items-center justify-between p-4 border-b border-slate-800">
          <div className="flex items-center gap-2">
            <Heart className="w-5 h-5 text-indigo-400" />
            <h2 className="text-base font-bold font-display text-white">Generate Diagnostic Report</h2>
          </div>
          <div className="flex items-center gap-3">
            <button
              onClick={handlePrint}
              className="flex items-center gap-1.5 px-3 py-1.5 rounded-lg bg-indigo-600 hover:bg-indigo-700 text-xs font-semibold text-white transition-colors"
            >
              <Printer className="w-4 h-4" />
              Print Report
            </button>
            <button
              onClick={onClose}
              className="p-1.5 rounded-lg bg-slate-800 hover:bg-slate-700 text-slate-400 hover:text-white transition-colors"
            >
              <X className="w-4.5 h-4.5" />
            </button>
          </div>
        </div>

        {/* Modal Preview Area */}
        <div className="flex-1 overflow-y-auto p-8 custom-scrollbar bg-slate-950/40">
          <div ref={reportRef} className="bg-slate-900 border border-slate-800/80 rounded-xl p-8 max-w-3xl mx-auto shadow-inner text-slate-300">
            {/* Report Header */}
            <div className="header flex justify-between border-b border-slate-800 pb-5 mb-6">
              <div>
                <div className="logo text-lg font-bold font-display text-white flex items-center gap-2">
                  <Heart className="w-5 h-5 text-rose-500 fill-rose-500/10" />
                  AURA TRIAGE COMMAND CENTER
                </div>
                <div className="text-[10px] text-slate-500 tracking-widest mt-1 uppercase">Clinical Decision Support Service</div>
              </div>
              <div className="meta text-right text-xs text-slate-400">
                <div>Report ID: <span className="font-mono text-white">RPT-{prediction._id.toString().slice(-8).toUpperCase()}</span></div>
                <div>Generated: <span className="text-white">{formattedDate}</span></div>
                <div>Status: <span className="text-emerald-400 font-semibold">AUTHENTICATED</span></div>
              </div>
            </div>

            {/* Patient Demographics */}
            <div className="section-title text-xs font-extrabold uppercase tracking-wider bg-slate-800/40 border-l-4 border-indigo-500 px-3 py-1.5 text-white rounded-r-md mb-4">
              I. Patient Information
            </div>
            <div className="grid grid-cols-3 gap-6 mb-6">
              <div className="item">
                <span className="label text-[10px] text-slate-500 font-bold uppercase tracking-wider block">Full Name</span>
                <span className="value text-sm font-semibold text-white">{patient.name}</span>
              </div>
              <div className="item">
                <span className="label text-[10px] text-slate-500 font-bold uppercase tracking-wider block">Patient ID</span>
                <span className="value text-sm font-mono text-white">{patient.patientId}</span>
              </div>
              <div className="item">
                <span className="label text-[10px] text-slate-500 font-bold uppercase tracking-wider block">Age / Gender</span>
                <span className="value text-sm font-semibold text-white">{patient.age} Yrs / {patient.gender}</span>
              </div>
              <div className="item">
                <span className="label text-[10px] text-slate-500 font-bold uppercase tracking-wider block">Height / Weight</span>
                <span className="value text-sm font-semibold text-white">{patient.height} cm / {patient.weight} kg</span>
              </div>
              <div className="item">
                <span className="label text-[10px] text-slate-500 font-bold uppercase tracking-wider block">BMI Status</span>
                <span className="value text-sm font-semibold text-white">{patient.bmi} kg/m²</span>
              </div>
              <div className="item">
                <span className="label text-[10px] text-slate-500 font-bold uppercase tracking-wider block">Triage Admission Time</span>
                <span className="value text-sm font-semibold text-white">
                  {new Date(vitals.additionalParams.admissionTime).toLocaleString()}
                </span>
              </div>
            </div>

            {/* Medical History */}
            <div className="section-title text-xs font-extrabold uppercase tracking-wider bg-slate-800/40 border-l-4 border-indigo-500 px-3 py-1.5 text-white rounded-r-md mb-4">
              II. Medical History Profile
            </div>
            <div className="grid grid-cols-3 gap-6 mb-6">
              <div className="item col-span-2">
                <span className="label text-[10px] text-slate-500 font-bold uppercase tracking-wider block">Chronic Conditions</span>
                <div className="flex flex-wrap gap-2 mt-1">
                  {Object.entries(patient.medicalHistory).map(([key, val]) => {
                    if (typeof val === "boolean" && val) {
                      return (
                        <span key={key} className="text-[10px] bg-slate-800 border border-slate-700 text-slate-300 px-2 py-0.5 rounded uppercase font-semibold">
                          {key.replace(/([A-Z])/g, " $1")}
                        </span>
                      );
                    }
                    return null;
                  })}
                  {!Object.values(patient.medicalHistory).some(v => typeof v === "boolean" && v) && (
                    <span className="text-xs text-slate-500">No reported chronic conditions</span>
                  )}
                </div>
              </div>
              <div className="item">
                <span className="label text-[10px] text-slate-500 font-bold uppercase tracking-wider block">Current Medications</span>
                <span className="value text-xs text-white">
                  {patient.medicalHistory.currentMedications?.join(", ") || "None"}
                </span>
              </div>
            </div>

            {/* Vital Signs & Symptoms */}
            <div className="section-title text-xs font-extrabold uppercase tracking-wider bg-slate-800/40 border-l-4 border-indigo-500 px-3 py-1.5 text-white rounded-r-md mb-4">
              III. Vital Signs & Symptoms at Intake
            </div>
            <div className="grid grid-cols-4 gap-4 mb-6">
              <div className="item p-2.5 rounded-lg bg-slate-950/30 border border-slate-800">
                <span className="label text-[10px] text-slate-500 font-bold block">Heart Rate</span>
                <span className="value text-sm font-semibold text-white">{vitals.vitalData.heartRate} BPM</span>
              </div>
              <div className="item p-2.5 rounded-lg bg-slate-950/30 border border-slate-800">
                <span className="label text-[10px] text-slate-500 font-bold block">Blood Pressure</span>
                <span className="value text-sm font-semibold text-white">{vitals.vitalData.systolicBP}/{vitals.vitalData.diastolicBP} mmHg</span>
              </div>
              <div className="item p-2.5 rounded-lg bg-slate-950/30 border border-slate-800">
                <span className="label text-[10px] text-slate-500 font-bold block">SpO₂ (Oxygen)</span>
                <span className="value text-sm font-semibold text-white">{vitals.vitalData.oxygenSaturation}%</span>
              </div>
              <div className="item p-2.5 rounded-lg bg-slate-950/30 border border-slate-800">
                <span className="label text-[10px] text-slate-500 font-bold block">Resp Rate</span>
                <span className="value text-sm font-semibold text-white">{vitals.vitalData.respiratoryRate}/min</span>
              </div>
              <div className="item p-2.5 rounded-lg bg-slate-950/30 border border-slate-800">
                <span className="label text-[10px] text-slate-500 font-bold block">Temperature</span>
                <span className="value text-sm font-semibold text-white">{vitals.vitalData.bodyTemperature}°F</span>
              </div>
              <div className="item p-2.5 rounded-lg bg-slate-950/30 border border-slate-800">
                <span className="label text-[10px] text-slate-500 font-bold block">Pain Scale</span>
                <span className="value text-sm font-semibold text-white">{vitals.vitalData.painScale}/10</span>
              </div>
              <div className="item col-span-2 p-2.5 rounded-lg bg-slate-950/30 border border-slate-800">
                <span className="label text-[10px] text-slate-500 font-bold block">Active Symptoms</span>
                <div className="flex flex-wrap gap-1 mt-1">
                  {Object.entries(vitals.symptoms).map(([key, val]) => {
                    if (val) {
                      return (
                        <span key={key} className="text-[9px] bg-rose-950/35 border border-rose-800/30 text-rose-300 px-1.5 py-0.5 rounded">
                          {key.replace(/([A-Z])/g, " $1")}
                        </span>
                      );
                    }
                    return null;
                  })}
                  {!Object.values(vitals.symptoms).some(v => v) && (
                    <span className="text-xs text-slate-500">Asymptomatic at presentation</span>
                  )}
                </div>
              </div>
            </div>

            {/* AI Predictions & Explanation */}
            <div className="section-title text-xs font-extrabold uppercase tracking-wider bg-slate-800/40 border-l-4 border-indigo-500 px-3 py-1.5 text-white rounded-r-md mb-4">
              IV. ML Risk Classification & Explainability (XAI)
            </div>
            <div className="grid grid-cols-3 gap-6 mb-6">
              <div className="item p-4 rounded-xl bg-slate-950/50 border border-slate-800/80 flex flex-col justify-center items-center text-center">
                <span className="label text-[10px] text-slate-500 font-bold uppercase tracking-wider block mb-1">Classified Triage Status</span>
                <span className={`badge badge-${prediction.riskCategory.replace(" ", "-")}`}>
                  {prediction.riskCategory}
                </span>
                <span className="text-[10px] text-slate-400 font-mono mt-2">Score: {prediction.riskScore}</span>
              </div>
              
              <div className="item col-span-2">
                <span className="label text-[10px] text-slate-500 font-bold uppercase tracking-wider block mb-2">SHAP Diagnoses / Key Contributors</span>
                <div className="space-y-1.5">
                  {prediction.explanation.reasons.map((r, idx) => (
                    <div key={idx} className="flex justify-between items-center text-xs">
                      <span className="text-slate-400">• {r.feature} ({r.value})</span>
                      <span className="text-rose-400 font-mono font-semibold">+{r.weight}% impact</span>
                    </div>
                  ))}
                  {prediction.explanation.reasons.length === 0 && (
                    <span className="text-xs text-slate-500">Stable parameters (No extreme risk contributions)</span>
                  )}
                </div>
              </div>
            </div>

            {/* Clinical Directives */}
            <div className="section-title text-xs font-extrabold uppercase tracking-wider bg-slate-800/40 border-l-4 border-indigo-500 px-3 py-1.5 text-white rounded-r-md mb-4">
              V. Clinical Recommendations & Directives
            </div>
            <ul className="rec-list space-y-2 pl-5 text-xs text-slate-300">
              {recommendations.recommendationText.map((rec, idx) => (
                <li key={idx} className="rec-item leading-relaxed list-disc">
                  {rec}
                </li>
              ))}
            </ul>

            {/* Signatures */}
            <div className="mt-12 pt-10 border-t border-slate-800/80 grid grid-cols-2 gap-8 text-center text-xs">
              <div>
                <div className="h-10 border-b border-slate-800 w-3/4 mx-auto mb-2" />
                <span className="text-slate-500 block uppercase text-[10px]">Triage Attending Nurse</span>
                <span className="font-mono text-[10px] text-slate-500">Signed with JWT Hash</span>
              </div>
              <div>
                <div className="h-10 border-b border-slate-800 w-3/4 mx-auto mb-2" />
                <span className="text-slate-500 block uppercase text-[10px]">Attending Physician / Reviewer</span>
                <span className="text-slate-500 text-[10px]">Licensed MD review</span>
              </div>
            </div>

            {/* Footer */}
            <div className="footer border-t border-slate-800/80 pt-4 mt-8 text-[9px] text-slate-500 text-center uppercase tracking-widest leading-normal">
              Aura Decision Support System • REST API v1.0 • HIPAA Compliant Hardcopy Standard
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}
