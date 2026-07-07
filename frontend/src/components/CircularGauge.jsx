import React from "react";

export default function CircularGauge({ score, category }) {
  // Determine color matching category
  const getColorClasses = (cat) => {
    switch (cat) {
      case "Critical":
        return {
          stroke: "url(#grad-critical)",
          text: "text-rose-500",
          bg: "bg-rose-500/10",
          border: "border-rose-500/30"
        };
      case "High Risk":
        return {
          stroke: "url(#grad-high)",
          text: "text-orange-500",
          bg: "bg-orange-500/10",
          border: "border-orange-500/30"
        };
      case "Moderate Risk":
        return {
          stroke: "url(#grad-moderate)",
          text: "text-amber-500",
          bg: "bg-amber-500/10",
          border: "border-amber-500/30"
        };
      case "Low Risk":
        return {
          stroke: "url(#grad-low)",
          text: "text-emerald-500",
          bg: "bg-emerald-500/10",
          border: "border-emerald-500/30"
        };
      default:
        return {
          stroke: "url(#grad-discharge)",
          text: "text-teal-500",
          bg: "bg-teal-500/10",
          border: "border-teal-500/30"
        };
    }
  };

  const style = getColorClasses(category);

  // SVG parameters
  const radius = 60;
  const strokeWidth = 10;
  const circumference = 2 * Math.PI * radius;
  // Calculate offset based on score (0-100)
  const strokeDashoffset = circumference - (score / 100) * circumference;

  return (
    <div className="flex flex-col items-center justify-center p-6 glass-card relative overflow-hidden">
      {/* Background soft glowing aura */}
      <div className={`absolute w-36 h-36 rounded-full blur-[60px] opacity-25 -z-10 transition-all duration-700 ${
        category === "Critical" ? "bg-rose-500" :
        category === "High Risk" ? "bg-orange-500" :
        category === "Moderate Risk" ? "bg-amber-500" :
        category === "Low Risk" ? "bg-emerald-500" : "bg-teal-500"
      }`} />
      
      <div className="relative w-40 h-40 flex items-center justify-center">
        <svg className="w-full h-full transform -rotate-90">
          <defs>
            <linearGradient id="grad-critical" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#f43f5e" />
              <stop offset="100%" stopColor="#be123c" />
            </linearGradient>
            <linearGradient id="grad-high" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#fb923c" />
              <stop offset="100%" stopColor="#c2410c" />
            </linearGradient>
            <linearGradient id="grad-moderate" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#facc15" />
              <stop offset="100%" stopColor="#b45309" />
            </linearGradient>
            <linearGradient id="grad-low" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#34d399" />
              <stop offset="100%" stopColor="#047857" />
            </linearGradient>
            <linearGradient id="grad-discharge" x1="0%" y1="0%" x2="100%" y2="100%">
              <stop offset="0%" stopColor="#2dd4bf" />
              <stop offset="100%" stopColor="#0f766e" />
            </linearGradient>
          </defs>
          
          {/* Background circle track */}
          <circle
            cx="80"
            cy="80"
            r={radius}
            className="stroke-slate-100 fill-transparent"
            strokeWidth={strokeWidth}
          />
          
          {/* Active progress ring */}
          <circle
            cx="80"
            cy="80"
            r={radius}
            className="fill-transparent transition-all duration-1000 ease-out"
            strokeWidth={strokeWidth}
            strokeDasharray={circumference}
            strokeDashoffset={strokeDashoffset}
            strokeLinecap="round"
            stroke={style.stroke}
          />
        </svg>

        {/* Center label displaying score */}
        <div className="absolute flex flex-col items-center text-center">
          <span className="text-sm font-bold tracking-wider text-slate-400 uppercase">Risk Score</span>
          <span className="text-4xl font-extrabold font-display leading-none tracking-tight text-slate-900 mt-1">
            {score}
          </span>
          <span className="text-[10px] text-slate-500 font-bold uppercase tracking-widest mt-1">0-100 scale</span>
        </div>
      </div>

      <div className={`mt-4 px-4 py-1.5 rounded-full border text-xs font-bold font-display uppercase tracking-widest ${style.text} ${style.bg} ${style.border}`}>
        {category}
      </div>
    </div>
  );
}
