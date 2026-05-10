"use client";

import { useEffect, useState } from "react";

export default function LoadingScreen() {
  const [progress, setProgress] = useState(0);
  const [phase, setPhase] = useState("Initializing neural pipeline...");

  useEffect(() => {
    const phases = [
      { at: 15, text: "Connecting to Jetson edge nodes..." },
      { at: 35, text: "Loading emotion inference models..." },
      { at: 55, text: "Bootstrapping presence mesh..." },
      { at: 75, text: "Syncing Digital Twin state..." },
      { at: 90, text: "Establishing WebSocket channels..." },
      { at: 100, text: "AURA operational ✓" },
    ];

    const interval = setInterval(() => {
      setProgress((prev) => {
        const next = Math.min(prev + 1.2, 100);
        const p = phases.find((p) => p.at <= next && p.at > prev);
        if (p) setPhase(p.text);
        return next;
      });
    }, 20);

    return () => clearInterval(interval);
  }, []);

  return (
    <div className="fixed inset-0 z-50 flex flex-col items-center justify-center bg-aura-bg">
      {/* Background gradient orbs */}
      <div className="absolute inset-0 overflow-hidden">
        <div
          className="absolute w-[500px] h-[500px] rounded-full opacity-20 blur-[120px] animate-pulse-slow"
          style={{
            background: "radial-gradient(circle, #00d4ff, transparent 70%)",
            top: "20%",
            left: "30%",
          }}
        />
        <div
          className="absolute w-[400px] h-[400px] rounded-full opacity-15 blur-[100px] animate-pulse-slow"
          style={{
            background: "radial-gradient(circle, #8b5cf6, transparent 70%)",
            bottom: "20%",
            right: "25%",
            animationDelay: "1s",
          }}
        />
      </div>

      {/* Logo + Title */}
      <div className="relative z-10 flex flex-col items-center gap-8">
        {/* AURA Logo */}
        <div className="relative">
          <div className="w-24 h-24 rounded-3xl bg-gradient-to-br from-aura-cyan via-aura-purple to-aura-pink p-[2px] animate-glow">
            <div className="w-full h-full rounded-3xl bg-aura-bg flex items-center justify-center">
              <svg width="48" height="48" viewBox="0 0 48 48" fill="none">
                <path
                  d="M24 4L6 14v20l18 10 18-10V14L24 4z"
                  stroke="url(#auraGrad)"
                  strokeWidth="2"
                  fill="none"
                />
                <circle cx="24" cy="24" r="8" fill="url(#auraGrad)" opacity="0.3" />
                <circle cx="24" cy="24" r="4" fill="url(#auraGrad)" />
                <defs>
                  <linearGradient id="auraGrad" x1="0" y1="0" x2="48" y2="48">
                    <stop stopColor="#00d4ff" />
                    <stop offset="0.5" stopColor="#8b5cf6" />
                    <stop offset="1" stopColor="#ec4899" />
                  </linearGradient>
                </defs>
              </svg>
            </div>
          </div>
          {/* Spinning ring */}
          <div className="absolute inset-[-8px] rounded-[28px] border border-aura-cyan/20 animate-spin-slow" />
        </div>

        <div className="text-center">
          <h1 className="text-4xl font-bold tracking-tight gradient-text mb-2">
            AURA
          </h1>
          <p className="text-aura-text-muted text-sm tracking-[0.3em] uppercase">
            Ambient Urban Reality Assistant
          </p>
        </div>

        {/* Progress bar */}
        <div className="w-72 space-y-3">
          <div className="h-1 bg-aura-card rounded-full overflow-hidden">
            <div
              className="h-full rounded-full transition-all duration-200 ease-out"
              style={{
                width: `${progress}%`,
                background: "linear-gradient(90deg, #00d4ff, #8b5cf6, #ec4899)",
              }}
            />
          </div>
          <p className="text-xs text-aura-text-muted font-mono text-center">
            {phase}
          </p>
        </div>
      </div>
    </div>
  );
}
