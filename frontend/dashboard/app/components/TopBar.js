"use client";

import useAuraStore from "../store/useAuraStore";
import {
  Activity,
  Cpu,
  Radio,
  Wifi,
  Clock,
  Zap,
  Shield,
} from "lucide-react";

export default function TopBar() {
  const metrics = useAuraStore((s) => s.metrics);
  const backendConnected = useAuraStore((s) => s.backendConnected);

  const formatUptime = (seconds) => {
    const h = Math.floor(seconds / 3600);
    const m = Math.floor((seconds % 3600) / 60);
    return `${h}h ${m}m`;
  };

  return (
    <header className="h-14 border-b border-aura-border bg-aura-surface/80 backdrop-blur-xl flex items-center px-4 gap-4 z-30 shrink-0">
      {/* Logo */}
      <div className="flex items-center gap-3">
        <div className="w-8 h-8 rounded-lg bg-gradient-to-br from-aura-cyan via-aura-purple to-aura-pink p-[1.5px]">
          <div className="w-full h-full rounded-[6px] bg-aura-surface flex items-center justify-center">
            <svg width="16" height="16" viewBox="0 0 48 48" fill="none">
              <path
                d="M24 4L6 14v20l18 10 18-10V14L24 4z"
                stroke="url(#tbGrad)"
                strokeWidth="3"
                fill="none"
              />
              <circle cx="24" cy="24" r="5" fill="url(#tbGrad)" />
              <defs>
                <linearGradient id="tbGrad" x1="0" y1="0" x2="48" y2="48">
                  <stop stopColor="#00d4ff" />
                  <stop offset="1" stopColor="#8b5cf6" />
                </linearGradient>
              </defs>
            </svg>
          </div>
        </div>
        <div>
          <h1 className="text-sm font-bold tracking-tight gradient-text leading-none">
            AURA
          </h1>
          <p className="text-[10px] text-aura-text-dim tracking-widest uppercase leading-none mt-0.5">
            Digital Twin
          </p>
        </div>
      </div>

      {/* Separator */}
      <div className="w-px h-6 bg-aura-border" />

      {/* Pipeline Status */}
      <div className="flex items-center gap-1.5">
        <div className={`zone-status-dot ${backendConnected ? "active" : "warning"}`} />
        <span className={`text-xs font-medium ${backendConnected ? "text-aura-emerald" : "text-aura-amber"}`}>
          {backendConnected ? "Pipeline Operational" : "Offline · Simulated"}
        </span>
      </div>

      {/* Spacer */}
      <div className="flex-1" />

      {/* Metrics Bar */}
      <div className="flex items-center gap-3">
        <MetricBadge
          icon={<Zap size={12} />}
          label="Latency"
          value={`${metrics.avgLatency}ms`}
          color={metrics.avgLatency < 200 ? "text-aura-emerald" : "text-aura-amber"}
        />
        <MetricBadge
          icon={<Activity size={12} />}
          label="Events/s"
          value={metrics.eventsPerSecond.toLocaleString()}
          color="text-aura-cyan"
        />
        <MetricBadge
          icon={<Cpu size={12} />}
          label="Jetson"
          value={`${metrics.activeJetsonNodes} nodes`}
          color="text-aura-purple"
        />
        <MetricBadge
          icon={<Wifi size={12} />}
          label="Clients"
          value={metrics.connectedClients}
          color="text-aura-blue"
        />
        <MetricBadge
          icon={<Clock size={12} />}
          label="Uptime"
          value={formatUptime(metrics.uptime)}
          color="text-aura-text-muted"
        />
      </div>

      {/* Separator */}
      <div className="w-px h-6 bg-aura-border" />

      {/* Security badge */}
      <div className="flex items-center gap-1.5 stat-pill">
        <Shield size={12} className="text-aura-emerald" />
        <span className="text-[10px] text-aura-emerald font-medium">
          Privacy-First
        </span>
      </div>
    </header>
  );
}

function MetricBadge({ icon, label, value, color }) {
  return (
    <div className="stat-pill flex items-center gap-2">
      <span className={color}>{icon}</span>
      <div className="flex flex-col">
        <span className="text-[9px] text-aura-text-dim uppercase leading-none">
          {label}
        </span>
        <span className={`text-[11px] font-mono font-semibold leading-none mt-0.5 ${color}`}>
          {value}
        </span>
      </div>
    </div>
  );
}
