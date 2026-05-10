"use client";

import useAuraStore, { EMOTION_COLORS } from "../store/useAuraStore";
import { BarChart3, TrendingUp, Brain, Heart, Target, Users } from "lucide-react";
import { AreaChart, Area, XAxis, YAxis, Tooltip, ResponsiveContainer, RadarChart, PolarGrid, PolarAngleAxis, Radar } from "recharts";

export default function AnalyticsPanel() {
  const zones = useAuraStore((s) => s.zones);
  const metrics = useAuraStore((s) => s.metrics);
  const emotionHistory = useAuraStore((s) => s.emotionHistory);
  const occupancyHistory = useAuraStore((s) => s.occupancyHistory);
  const selectedZone = useAuraStore((s) => s.getSelectedZone());

  const emotionDist = zones.reduce((acc, z) => {
    acc[z.emotion] = (acc[z.emotion] || 0) + 1;
    return acc;
  }, {});

  const radarData = Object.entries(emotionDist).map(([e, c]) => ({
    emotion: e.charAt(0).toUpperCase() + e.slice(1),
    value: (c / zones.length) * 100,
  }));

  const tooltipStyle = { background: "#161b22", border: "1px solid #21262d", borderRadius: "8px", fontSize: "11px", color: "#e6edf3" };

  return (
    <aside className="w-80 border-l border-aura-border bg-aura-surface/50 backdrop-blur-xl flex flex-col shrink-0 overflow-hidden">
      <div className="p-4 border-b border-aura-border">
        <div className="flex items-center gap-2">
          <BarChart3 size={16} className="text-aura-purple" />
          <h2 className="text-sm font-semibold text-aura-text">Analytics & Insights</h2>
        </div>
      </div>
      <div className="flex-1 overflow-y-auto p-3 space-y-3">
        {selectedZone ? <ZoneDetail zone={selectedZone} /> : <OverallInsights metrics={metrics} />}

        {/* Emotion Radar */}
        <div className="glass-card p-3 rounded-xl">
          <div className="flex items-center gap-2 mb-3">
            <Brain size={13} className="text-aura-purple" />
            <span className="text-xs font-semibold text-aura-text">Emotion Distribution</span>
          </div>
          <div className="h-40">
            <ResponsiveContainer width="100%" height="100%">
              <RadarChart data={radarData} outerRadius="70%">
                <PolarGrid stroke="#21262d" />
                <PolarAngleAxis dataKey="emotion" tick={{ fill: "#8b949e", fontSize: 10 }} />
                <Radar dataKey="value" stroke="#8b5cf6" fill="#8b5cf6" fillOpacity={0.2} strokeWidth={2} />
              </RadarChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Occupancy Trend */}
        <div className="glass-card p-3 rounded-xl">
          <div className="flex items-center gap-2 mb-3">
            <Users size={13} className="text-aura-cyan" />
            <span className="text-xs font-semibold text-aura-text">Occupancy — 24h</span>
          </div>
          <div className="h-28">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={occupancyHistory.slice(-12)}>
                <defs>
                  <linearGradient id="occGrad" x1="0" y1="0" x2="0" y2="1">
                    <stop offset="0%" stopColor="#00d4ff" stopOpacity={0.3} />
                    <stop offset="100%" stopColor="#00d4ff" stopOpacity={0} />
                  </linearGradient>
                </defs>
                <XAxis dataKey="hour" tick={{ fill: "#484f58", fontSize: 9 }} axisLine={false} tickLine={false} />
                <YAxis hide />
                <Tooltip contentStyle={tooltipStyle} />
                <Area type="monotone" dataKey="count" stroke="#00d4ff" fill="url(#occGrad)" strokeWidth={2} />
              </AreaChart>
            </ResponsiveContainer>
          </div>
        </div>

        {/* Emotion Trend */}
        <div className="glass-card p-3 rounded-xl">
          <div className="flex items-center gap-2 mb-3">
            <Heart size={13} className="text-aura-pink" />
            <span className="text-xs font-semibold text-aura-text">Emotion Trends</span>
          </div>
          <div className="h-32">
            <ResponsiveContainer width="100%" height="100%">
              <AreaChart data={emotionHistory.slice(-12)}>
                <defs>
                  <linearGradient id="cG" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#10b981" stopOpacity={0.3} /><stop offset="100%" stopColor="#10b981" stopOpacity={0} /></linearGradient>
                  <linearGradient id="fG" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#0066ff" stopOpacity={0.3} /><stop offset="100%" stopColor="#0066ff" stopOpacity={0} /></linearGradient>
                  <linearGradient id="eG" x1="0" y1="0" x2="0" y2="1"><stop offset="0%" stopColor="#f59e0b" stopOpacity={0.3} /><stop offset="100%" stopColor="#f59e0b" stopOpacity={0} /></linearGradient>
                </defs>
                <XAxis dataKey="hour" tick={{ fill: "#484f58", fontSize: 9 }} axisLine={false} tickLine={false} />
                <YAxis hide />
                <Tooltip contentStyle={tooltipStyle} />
                <Area type="monotone" dataKey="calm" stroke="#10b981" fill="url(#cG)" strokeWidth={1.5} stackId="1" />
                <Area type="monotone" dataKey="focused" stroke="#0066ff" fill="url(#fG)" strokeWidth={1.5} stackId="1" />
                <Area type="monotone" dataKey="energized" stroke="#f59e0b" fill="url(#eG)" strokeWidth={1.5} stackId="1" />
              </AreaChart>
            </ResponsiveContainer>
          </div>
          <div className="flex items-center gap-3 mt-2">
            {[["#10b981","Calm"],["#0066ff","Focus"],["#f59e0b","Energy"]].map(([c,l])=>(
              <div key={l} className="flex items-center gap-1">
                <div className="w-2 h-2 rounded-full" style={{backgroundColor:c}} />
                <span className="text-[10px] text-aura-text-dim">{l}</span>
              </div>
            ))}
          </div>
        </div>
      </div>
    </aside>
  );
}

function OverallInsights({ metrics }) {
  return (
    <div className="glass-card p-3 rounded-xl">
      <div className="flex items-center gap-2 mb-3">
        <TrendingUp size={13} className="text-aura-emerald" />
        <span className="text-xs font-semibold text-aura-text">System Overview</span>
      </div>
      <div className="grid grid-cols-2 gap-2">
        <SC label="Wellbeing" value={`${Math.round(metrics.avgWellbeing*100)}%`} color="text-aura-emerald" />
        <SC label="Occupancy" value={metrics.totalOccupancy} color="text-aura-cyan" />
        <SC label="Avg Latency" value={`${metrics.avgLatency}ms`} color="text-aura-purple" />
        <SC label="Pipeline" value="✓ Live" color="text-aura-emerald" />
      </div>
    </div>
  );
}

function ZoneDetail({ zone }) {
  return (
    <div className="glass-card p-3 rounded-xl border-l-2" style={{borderLeftColor:zone.color}}>
      <div className="flex items-center gap-2 mb-2">
        <Target size={13} style={{color:zone.color}} />
        <span className="text-xs font-semibold text-aura-text">{zone.name}</span>
      </div>
      <div className="grid grid-cols-2 gap-2">
        <SC label="Emotion" value={zone.emotion} color="text-aura-text" cap />
        <SC label="Occupancy" value={`${zone.occupancy}/${zone.maxOccupancy}`} color="text-aura-cyan" />
        <SC label="Valence" value={zone.valence.toFixed(2)} color="text-aura-emerald" />
        <SC label="Arousal" value={zone.arousal.toFixed(2)} color="text-aura-amber" />
        <SC label="Light" value={`${zone.lightLevel}%`} color="text-aura-purple" />
        <SC label="Temp" value={`${zone.temperature}°C`} color="text-aura-pink" />
      </div>
    </div>
  );
}

function SC({ label, value, color, cap }) {
  return (
    <div className="bg-aura-bg/40 rounded-lg p-2">
      <div className="text-[9px] text-aura-text-dim uppercase mb-0.5">{label}</div>
      <div className={`text-sm font-mono font-bold ${color} ${cap?"capitalize":""}`}>{value}</div>
    </div>
  );
}
