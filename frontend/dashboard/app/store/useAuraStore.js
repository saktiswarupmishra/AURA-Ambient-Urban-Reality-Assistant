"use client";
/**
 * AURA — Zustand Global State Store
 * Manages zone states, emotion events, occupancy, and system metrics.
 * Connects to backend via WebSocket for real-time data, with client-side
 * simulation fallback when backend is unavailable.
 */
import { create } from "zustand";
import { api, ws } from "../lib/api";

// ─── Constants ──────────────────────────────────────────────────
const EMOTIONS = ["calm", "focused", "energized", "stressed", "joyful", "contemplative"];
const EMOTION_COLORS = {
  calm: "#10b981", focused: "#0066ff", energized: "#f59e0b",
  stressed: "#ef4444", joyful: "#ec4899", contemplative: "#8b5cf6",
  happy: "#ec4899", neutral: "#8b949e", sad: "#3b82f6",
  angry: "#ef4444", fearful: "#f59e0b", surprised: "#a855f7", disgusted: "#6b7280",
};
const EMOTION_ICONS = {
  calm: "🧘", focused: "🎯", energized: "⚡", stressed: "😰",
  joyful: "😊", contemplative: "🤔", happy: "😊", neutral: "😐",
  sad: "😢", angry: "😡", fearful: "😨", surprised: "😲", disgusted: "🤢",
};

// ─── Initial Zone Data ──────────────────────────────────────────
const INITIAL_ZONES = [
  { id: "zone-lobby", name: "Grand Lobby", type: "public", floor: 1, occupancy: 12, maxOccupancy: 50,
    emotion: "calm", valence: 0.72, arousal: 0.35, confidence: 0.94, lightLevel: 75,
    temperature: 22.5, soundLevel: 35, color: "#10b981", position: [0,0,0], size: [8,3,6], status: "active" },
  { id: "zone-focus-01", name: "Focus Pod Alpha", type: "workspace", floor: 2, occupancy: 4, maxOccupancy: 8,
    emotion: "focused", valence: 0.65, arousal: 0.55, confidence: 0.91, lightLevel: 60,
    temperature: 21.0, soundLevel: 22, color: "#0066ff", position: [-5,3.5,-3], size: [4,3,4], status: "active" },
  { id: "zone-collab-01", name: "Collab Space Beta", type: "collaboration", floor: 2, occupancy: 8, maxOccupancy: 16,
    emotion: "energized", valence: 0.8, arousal: 0.7, confidence: 0.88, lightLevel: 85,
    temperature: 23.0, soundLevel: 52, color: "#f59e0b", position: [5,3.5,-3], size: [5,3,5], status: "active" },
  { id: "zone-wellness", name: "Wellness Suite", type: "wellness", floor: 1, occupancy: 2, maxOccupancy: 6,
    emotion: "calm", valence: 0.85, arousal: 0.2, confidence: 0.96, lightLevel: 40,
    temperature: 24.0, soundLevel: 15, color: "#8b5cf6", position: [-5,0,3], size: [4,3,3], status: "active" },
  { id: "zone-cafe", name: "Sky Café", type: "social", floor: 3, occupancy: 18, maxOccupancy: 30,
    emotion: "joyful", valence: 0.88, arousal: 0.65, confidence: 0.85, lightLevel: 90,
    temperature: 22.0, soundLevel: 58, color: "#ec4899", position: [0,7,0], size: [7,3,5], status: "active" },
  { id: "zone-exec", name: "Executive Suite", type: "private", floor: 3, occupancy: 3, maxOccupancy: 10,
    emotion: "contemplative", valence: 0.6, arousal: 0.45, confidence: 0.92, lightLevel: 55,
    temperature: 21.5, soundLevel: 28, color: "#00d4ff", position: [5,7,3], size: [4,3,4], status: "active" },
];

// ─── Helpers ────────────────────────────────────────────────────
function vary(v, r=0.05) { return Math.max(0, Math.min(1, v + (Math.random()-0.5)*r*2)); }
function varyInt(v, r=2, mn=0, mx=100) { return Math.max(mn, Math.min(mx, v + Math.round((Math.random()-0.5)*r*2))); }

// ─── Store ──────────────────────────────────────────────────────
const useAuraStore = create((set, get) => ({
  // ─── State ──────────────────────────────────────
  zones: INITIAL_ZONES,
  selectedZoneId: null,
  backendConnected: false,

  selectZone: (zoneId) => set({ selectedZoneId: zoneId }),
  getSelectedZone: () => {
    const { zones, selectedZoneId } = get();
    return zones.find((z) => z.id === selectedZoneId) || null;
  },

  // ─── System Metrics ─────────────────────────────
  metrics: {
    avgLatency: 142, p99Latency: 189, eventsPerSecond: 1247,
    activeJetsonNodes: 3, connectedClients: 8, uptime: 86400,
    totalOccupancy: 47, avgWellbeing: 0.78, pipelineHealth: "operational",
  },

  // ─── Analytics ──────────────────────────────────
  emotionHistory: Array.from({ length: 24 }, (_, i) => ({
    hour: `${String(i).padStart(2,"0")}:00`,
    calm: 30+Math.random()*20, focused: 20+Math.random()*30,
    energized: 15+Math.random()*20, stressed: 5+Math.random()*10, joyful: 10+Math.random()*15,
  })),
  occupancyHistory: Array.from({ length: 24 }, (_, i) => ({
    hour: `${String(i).padStart(2,"0")}:00`,
    count: Math.round(5+Math.sin((i/24)*Math.PI*2-Math.PI/2)*20+Math.random()*8+20),
  })),

  // ─── Event Feed ─────────────────────────────────
  eventFeed: [],
  addEvent: (event) => set((s) => ({
    eventFeed: [{ ...event, id: Date.now()+Math.random(), timestamp: Date.now() }, ...s.eventFeed.slice(0,49)],
  })),

  // ─── Backend Connection ─────────────────────────
  connectBackend: () => {
    const { applyWsMessage } = get();

    // Try WebSocket
    ws.connect((msg) => applyWsMessage(msg));

    // Fetch initial metrics
    api.getMetrics().then((data) => {
      if (data) {
        set({
          backendConnected: true,
          metrics: {
            avgLatency: Math.round(data.avg_latency_ms),
            p99Latency: Math.round(data.p99_latency_ms),
            eventsPerSecond: data.events_per_second,
            activeJetsonNodes: data.active_jetson_nodes,
            connectedClients: data.connected_clients,
            uptime: data.uptime_seconds,
            totalOccupancy: get().metrics.totalOccupancy,
            avgWellbeing: get().metrics.avgWellbeing,
            pipelineHealth: "operational",
          },
        });
      }
    });
  },

  disconnectBackend: () => {
    ws.disconnect();
    set({ backendConnected: false });
  },

  applyWsMessage: (msg) => {
    const { zones, addEvent } = get();

    if (msg.type === "emotion_update") {
      const updatedZones = zones.map((z) => {
        if (z.id === msg.zone_id) {
          const emo = msg.emotion || z.emotion;
          return {
            ...z,
            emotion: emo,
            valence: msg.valence ?? z.valence,
            arousal: msg.arousal ?? z.arousal,
            confidence: msg.confidence ?? z.confidence,
            color: EMOTION_COLORS[emo] || z.color,
          };
        }
        return z;
      });
      set({ zones: updatedZones });
      addEvent({
        type: "emotion", severity: "info",
        msg: `${EMOTION_ICONS[msg.emotion]||"🔵"} Emotion → ${msg.emotion} in ${msg.zone_id}`,
        zoneId: msg.zone_id,
      });
    } else if (msg.type === "occupancy_update") {
      const updatedZones = zones.map((z) => {
        if (z.id === msg.zone_id) {
          return { ...z, occupancy: msg.count ?? z.occupancy };
        }
        return z;
      });
      set({ zones: updatedZones });
    } else if (msg.type === "pong") {
      // Heartbeat response
    }
  },

  // ─── Simulation Tick (fallback) ─────────────────
  tick: () => {
    const { zones, addEvent, backendConnected } = get();

    // If backend is connected, real data comes via WebSocket
    // Still run soft simulation for smooth UI updates
    const updatedZones = zones.map((zone) => {
      const shouldShift = Math.random() < (backendConnected ? 0.01 : 0.03);
      const newEmotion = shouldShift ? EMOTIONS[Math.floor(Math.random()*EMOTIONS.length)] : zone.emotion;
      return {
        ...zone,
        emotion: newEmotion,
        valence: vary(zone.valence, 0.03),
        arousal: vary(zone.arousal, 0.03),
        occupancy: backendConnected ? zone.occupancy : varyInt(zone.occupancy, 1, 0, zone.maxOccupancy),
        lightLevel: varyInt(zone.lightLevel, 2, 10, 100),
        temperature: Math.max(18, Math.min(28, Math.round((zone.temperature + (Math.random()-0.5)*0.2)*10)/10)),
        color: EMOTION_COLORS[newEmotion] || zone.color,
      };
    });

    if (!backendConnected && Math.random() < 0.15) {
      const z = updatedZones[Math.floor(Math.random()*updatedZones.length)];
      const evts = [
        { type: "emotion", msg: `${EMOTION_ICONS[z.emotion]||"🔵"} Emotion → ${z.emotion} in ${z.name}`, severity: "info" },
        { type: "occupancy", msg: `👥 Occupancy: ${z.occupancy} in ${z.name}`, severity: "info" },
        { type: "actuation", msg: `💡 Light → ${z.lightLevel}% in ${z.name}`, severity: "success" },
      ];
      addEvent({ ...evts[Math.floor(Math.random()*evts.length)], zoneId: z.id, zoneName: z.name });
    }

    const totalOcc = updatedZones.reduce((s,z) => s+z.occupancy, 0);
    const avgWell = updatedZones.reduce((s,z) => s+z.valence, 0) / updatedZones.length;

    set((s) => ({
      zones: updatedZones,
      metrics: {
        ...s.metrics,
        avgLatency: varyInt(s.metrics.avgLatency, 5, 80, 200),
        eventsPerSecond: varyInt(s.metrics.eventsPerSecond, 50, 800, 2000),
        totalOccupancy: totalOcc,
        avgWellbeing: Math.round(avgWell*100)/100,
        uptime: s.metrics.uptime + 1,
      },
    }));
  },
}));

export { EMOTION_COLORS, EMOTION_ICONS, EMOTIONS };
export default useAuraStore;
