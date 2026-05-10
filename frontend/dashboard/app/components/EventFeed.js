"use client";

import { useEffect, useRef } from "react";
import useAuraStore from "../store/useAuraStore";
import { Radio } from "lucide-react";

export default function EventFeed() {
  const events = useAuraStore((s) => s.eventFeed);
  const feedRef = useRef(null);

  useEffect(() => {
    if (feedRef.current) {
      feedRef.current.scrollTop = 0;
    }
  }, [events.length]);

  if (events.length === 0) return null;

  const severityColors = {
    info: "border-aura-cyan/20 text-aura-cyan",
    success: "border-aura-emerald/20 text-aura-emerald",
    warning: "border-aura-amber/20 text-aura-amber",
    error: "border-aura-red/20 text-aura-red",
  };

  return (
    <div className="absolute bottom-4 left-4 z-20 w-80">
      <div className="glass-card p-3 rounded-xl">
        <div className="flex items-center gap-2 mb-2">
          <Radio size={12} className="text-aura-cyan animate-pulse" />
          <span className="text-[10px] font-semibold text-aura-text-muted uppercase tracking-wider">
            Live Events
          </span>
          <span className="ml-auto stat-pill text-[9px] text-aura-text-dim">
            {events.length}
          </span>
        </div>

        <div
          ref={feedRef}
          className="max-h-32 overflow-y-auto space-y-1"
        >
          {events.slice(0, 8).map((event, i) => (
            <div
              key={event.id}
              className={`text-[11px] py-1.5 px-2 rounded-lg border-l-2 ${
                severityColors[event.severity] || severityColors.info
              } bg-aura-bg/30 animate-fade-in`}
              style={{ animationDelay: `${i * 50}ms` }}
            >
              <span className="text-aura-text-muted">{event.msg}</span>
              <span className="ml-2 text-[9px] text-aura-text-dim font-mono">
                {new Date(event.timestamp).toLocaleTimeString("en-US", {
                  hour12: false,
                  hour: "2-digit",
                  minute: "2-digit",
                  second: "2-digit",
                })}
              </span>
            </div>
          ))}
        </div>
      </div>
    </div>
  );
}
