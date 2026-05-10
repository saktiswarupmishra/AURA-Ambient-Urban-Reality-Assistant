"use client";

import useAuraStore, { EMOTION_ICONS } from "../store/useAuraStore";
import {
  Users,
  Thermometer,
  Sun,
  Volume2,
  ChevronRight,
  MapPin,
  Layers,
} from "lucide-react";

export default function Sidebar() {
  const zones = useAuraStore((s) => s.zones);
  const selectedZoneId = useAuraStore((s) => s.selectedZoneId);
  const selectZone = useAuraStore((s) => s.selectZone);
  const metrics = useAuraStore((s) => s.metrics);

  return (
    <aside className="w-72 border-r border-aura-border bg-aura-surface/50 backdrop-blur-xl flex flex-col shrink-0 overflow-hidden">
      {/* Header */}
      <div className="p-4 border-b border-aura-border">
        <div className="flex items-center justify-between mb-3">
          <div className="flex items-center gap-2">
            <Layers size={16} className="text-aura-cyan" />
            <h2 className="text-sm font-semibold text-aura-text">
              Environment Zones
            </h2>
          </div>
          <span className="stat-pill text-[10px] text-aura-cyan">
            {zones.length} active
          </span>
        </div>

        {/* Summary stats */}
        <div className="grid grid-cols-2 gap-2">
          <div className="glass-card p-2.5 rounded-xl">
            <div className="flex items-center gap-1.5 mb-1">
              <Users size={11} className="text-aura-purple" />
              <span className="text-[10px] text-aura-text-dim uppercase">
                Occupancy
              </span>
            </div>
            <span className="text-lg font-bold font-mono text-aura-text">
              {metrics.totalOccupancy}
            </span>
          </div>
          <div className="glass-card p-2.5 rounded-xl">
            <div className="flex items-center gap-1.5 mb-1">
              <span className="text-[10px]">🧠</span>
              <span className="text-[10px] text-aura-text-dim uppercase">
                Wellbeing
              </span>
            </div>
            <span className="text-lg font-bold font-mono text-aura-emerald">
              {Math.round(metrics.avgWellbeing * 100)}%
            </span>
          </div>
        </div>
      </div>

      {/* Zone List */}
      <div className="flex-1 overflow-y-auto p-2 space-y-1.5">
        {zones.map((zone) => (
          <ZoneCard
            key={zone.id}
            zone={zone}
            isSelected={zone.id === selectedZoneId}
            onSelect={() => selectZone(zone.id === selectedZoneId ? null : zone.id)}
          />
        ))}
      </div>
    </aside>
  );
}

function ZoneCard({ zone, isSelected, onSelect }) {
  const emotionIcon = EMOTION_ICONS[zone.emotion] || "🔵";

  return (
    <button
      onClick={onSelect}
      className={`w-full text-left p-3 rounded-xl transition-all duration-300 group ${
        isSelected
          ? "glass-card border-aura-cyan/30 shadow-aura-glow-sm"
          : "hover:bg-aura-card/40 border border-transparent"
      }`}
    >
      {/* Zone Name + Status */}
      <div className="flex items-center justify-between mb-2">
        <div className="flex items-center gap-2">
          <div
            className="w-2.5 h-2.5 rounded-full shrink-0"
            style={{
              backgroundColor: zone.color,
              boxShadow: `0 0 8px ${zone.color}60`,
            }}
          />
          <span className="text-sm font-medium text-aura-text truncate">
            {zone.name}
          </span>
        </div>
        <ChevronRight
          size={14}
          className={`text-aura-text-dim transition-transform duration-200 ${
            isSelected ? "rotate-90 text-aura-cyan" : "group-hover:translate-x-0.5"
          }`}
        />
      </div>

      {/* Emotion + Floor */}
      <div className="flex items-center gap-2 mb-2">
        <span className="text-xs">{emotionIcon}</span>
        <span
          className="text-xs font-medium capitalize"
          style={{ color: zone.color }}
        >
          {zone.emotion}
        </span>
        <span className="text-aura-text-dim text-[10px]">•</span>
        <span className="text-[10px] text-aura-text-dim flex items-center gap-0.5">
          <MapPin size={9} /> Floor {zone.floor}
        </span>
      </div>

      {/* Metrics Row */}
      <div className="flex items-center gap-3 text-[10px] text-aura-text-muted">
        <span className="flex items-center gap-1">
          <Users size={10} />
          {zone.occupancy}/{zone.maxOccupancy}
        </span>
        <span className="flex items-center gap-1">
          <Sun size={10} />
          {zone.lightLevel}%
        </span>
        <span className="flex items-center gap-1">
          <Thermometer size={10} />
          {zone.temperature}°
        </span>
        <span className="flex items-center gap-1">
          <Volume2 size={10} />
          {zone.soundLevel}dB
        </span>
      </div>

      {/* Confidence bar */}
      {isSelected && (
        <div className="mt-2.5 space-y-1.5 animate-fade-in">
          <div className="flex justify-between text-[10px]">
            <span className="text-aura-text-dim">Confidence</span>
            <span className="text-aura-cyan font-mono">
              {Math.round(zone.confidence * 100)}%
            </span>
          </div>
          <div className="h-1 bg-aura-bg rounded-full overflow-hidden">
            <div
              className="h-full rounded-full transition-all duration-500"
              style={{
                width: `${zone.confidence * 100}%`,
                background: `linear-gradient(90deg, ${zone.color}, ${zone.color}80)`,
              }}
            />
          </div>

          <div className="grid grid-cols-2 gap-1.5 mt-2">
            <div className="bg-aura-bg/50 rounded-lg p-2 text-center">
              <div className="text-[9px] text-aura-text-dim uppercase mb-0.5">
                Valence
              </div>
              <div className="text-xs font-mono font-bold text-aura-emerald">
                {zone.valence.toFixed(2)}
              </div>
            </div>
            <div className="bg-aura-bg/50 rounded-lg p-2 text-center">
              <div className="text-[9px] text-aura-text-dim uppercase mb-0.5">
                Arousal
              </div>
              <div className="text-xs font-mono font-bold text-aura-amber">
                {zone.arousal.toFixed(2)}
              </div>
            </div>
          </div>
        </div>
      )}
    </button>
  );
}
