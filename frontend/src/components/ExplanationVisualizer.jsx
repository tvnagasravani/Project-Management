import React from "react";
import { AlertCircle, ShieldAlert } from "lucide-react";

export default function ExplanationVisualizer({ contributions, reasons }) {
  // Sort contributions by absolute weight descending (already sorted, but let's be sure)
  const sortedContributions = [...contributions].sort((a, b) => b.weight - a.weight);

  return (
    <div className="glass-card p-6 h-full flex flex-col bg-white">
      <div className="flex items-center justify-between mb-4 border-b border-slate-100 pb-3">
        <h3 className="text-sm font-extrabold font-display tracking-wide text-slate-900 flex items-center gap-2">
          <ShieldAlert className="text-indigo-600 w-5 h-5" />
          Explainable AI (XAI) Diagnosis
        </h3>
        <span className="text-[10px] text-indigo-600 font-extrabold uppercase tracking-widest px-2.5 py-0.5 rounded-full bg-indigo-50 border border-indigo-100">
          SHAP Analysis
        </span>
      </div>

      {/* Triage reasons summary */}
      {reasons && reasons.length > 0 && (
        <div className="mb-5 p-3.5 rounded-xl bg-slate-50 border border-slate-100">
          <div className="flex items-center gap-2 text-[10px] font-extrabold text-rose-600 uppercase tracking-widest mb-2.5">
            <AlertCircle className="w-4 h-4" />
            Primary Clinical Risk Drivers
          </div>
          <div className="flex flex-wrap gap-2">
            {reasons.map((r, i) => (
              <div
                key={i}
                className="flex items-center gap-1.5 px-3 py-1 rounded-lg bg-rose-50 border border-rose-100 text-xs text-slate-700 font-medium"
              >
                <span className="font-bold text-rose-600">{r.feature}:</span>
                <span className="text-slate-950 font-semibold">{r.value}</span>
                <span className="text-[10px] text-slate-400">({r.weight}%)</span>
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Feature Contributions bar charts */}
      <div className="flex-1 overflow-y-auto pr-1 space-y-3.5 max-h-[320px] custom-scrollbar">
        <span className="text-[9px] text-slate-500 uppercase font-bold tracking-widest block mb-1">
          Feature Contribution Weights
        </span>
        {sortedContributions.map((c, i) => {
          const isPos = c.direction === "positive";
          return (
            <div key={i} className="space-y-1">
              <div className="flex justify-between text-xs font-semibold">
                <span className="text-slate-700">{c.feature}</span>
                <span className={`font-mono font-bold ${isPos ? "text-rose-600" : "text-teal-600"}`}>
                  {isPos ? "+" : "-"}{c.weight}%
                </span>
              </div>
              <div className="w-full h-3 rounded-full bg-slate-100 overflow-hidden flex border border-slate-200/50">
                {/* Visual SHAP horizontal bar */}
                <div
                  className={`h-full rounded-full transition-all duration-1000 ${
                    isPos
                      ? "bg-gradient-to-r from-rose-500 to-rose-600 shadow-sm"
                      : "bg-gradient-to-r from-teal-500 to-teal-600 shadow-sm"
                  }`}
                  style={{ width: `${c.weight}%` }}
                />
              </div>
            </div>
          );
        })}
      </div>
      
      {/* Legend */}
      <div className="flex items-center gap-4 border-t border-slate-100 pt-3 mt-4 text-[9px] uppercase font-bold tracking-wider text-slate-450">
        <div className="flex items-center gap-1.5">
          <div className="w-2.5 h-2.5 rounded bg-rose-500" />
          <span className="text-slate-500">Increases Risk Score</span>
        </div>
        <div className="flex items-center gap-1.5">
          <div className="w-2.5 h-2.5 rounded bg-teal-500" />
          <span className="text-slate-500">Stabilizes Patient (Reduces Risk)</span>
        </div>
      </div>
    </div>
  );
}
