"use client";
/**
 * AURA — API Client
 * Handles all REST API calls and WebSocket connection to the backend.
 */

const API_BASE = process.env.NEXT_PUBLIC_API_URL || "http://localhost:8000";
const WS_URL = process.env.NEXT_PUBLIC_WS_URL || "ws://localhost:8000";

// ─── REST API Client ────────────────────────────────────────────
class AuraAPI {
  constructor() {
    this.baseUrl = API_BASE;
    this.token = null;
  }

  setToken(token) {
    this.token = token;
  }

  async _fetch(path, options = {}) {
    const headers = {
      "Content-Type": "application/json",
      ...options.headers,
    };
    if (this.token) {
      headers["Authorization"] = `Bearer ${this.token}`;
    }
    try {
      const res = await fetch(`${this.baseUrl}${path}`, { ...options, headers });
      if (!res.ok) throw new Error(`API ${res.status}: ${res.statusText}`);
      return await res.json();
    } catch (err) {
      console.warn(`AURA API error (${path}):`, err.message);
      return null;
    }
  }

  // Auth
  async login(username, password) {
    return this._fetch("/api/v1/auth/login", {
      method: "POST",
      body: JSON.stringify({ username, password }),
    });
  }

  // Health
  async getHealth() {
    return this._fetch("/health");
  }

  async getMetrics() {
    return this._fetch("/metrics");
  }

  // Zones
  async getZones() {
    return this._fetch("/api/v1/zones/");
  }

  async getZone(zoneId) {
    return this._fetch(`/api/v1/zones/${zoneId}`);
  }

  // Analytics
  async getMoodTrends(zoneId, period = "24h") {
    return this._fetch(`/api/v1/analytics/mood/${zoneId}?period=${period}`);
  }

  async getOccupancyTrends(zoneId, period = "24h") {
    return this._fetch(`/api/v1/analytics/occupancy/${zoneId}?period=${period}`);
  }

  async getWellbeingSummary() {
    return this._fetch("/api/v1/analytics/wellbeing/summary");
  }

  // Twin
  async getTwinState() {
    return this._fetch("/api/v1/twin/state");
  }

  async getFloorPlan() {
    return this._fetch("/api/v1/twin/floor-plan");
  }

  // Actuation
  async setLighting(command) {
    return this._fetch("/api/v1/actuate/lighting", {
      method: "POST",
      body: JSON.stringify(command),
    });
  }

  async setHVAC(command) {
    return this._fetch("/api/v1/actuate/hvac", {
      method: "POST",
      body: JSON.stringify(command),
    });
  }

  async setAudio(command) {
    return this._fetch("/api/v1/actuate/audio", {
      method: "POST",
      body: JSON.stringify(command),
    });
  }
}

// ─── WebSocket Client ───────────────────────────────────────────
class AuraWebSocket {
  constructor() {
    this.ws = null;
    this.url = `${WS_URL}/ws/live`;
    this._handlers = {};
    this._reconnectTimer = null;
    this._reconnectAttempts = 0;
    this._maxReconnect = 10;
  }

  connect(onMessage) {
    if (typeof window === "undefined") return; // SSR guard

    try {
      this.ws = new WebSocket(this.url);

      this.ws.onopen = () => {
        console.log("🔌 AURA WebSocket connected");
        this._reconnectAttempts = 0;
        // Subscribe to all zones
        this.ws.send(JSON.stringify({
          type: "subscribe",
          zones: ["zone-lobby", "zone-focus-01", "zone-collab-01", "zone-wellness", "zone-cafe", "zone-exec"],
        }));
      };

      this.ws.onmessage = (event) => {
        try {
          const data = JSON.parse(event.data);
          if (onMessage) onMessage(data);
          // Dispatch to specific handlers
          const handler = this._handlers[data.type];
          if (handler) handler(data);
        } catch (e) {
          console.warn("WS parse error:", e);
        }
      };

      this.ws.onclose = () => {
        console.log("🔌 WebSocket disconnected");
        this._scheduleReconnect(onMessage);
      };

      this.ws.onerror = (err) => {
        console.warn("🔌 WebSocket error — backend may be offline");
      };
    } catch (e) {
      console.warn("🔌 WebSocket connection failed:", e.message);
      this._scheduleReconnect(onMessage);
    }
  }

  on(eventType, handler) {
    this._handlers[eventType] = handler;
  }

  send(data) {
    if (this.ws && this.ws.readyState === WebSocket.OPEN) {
      this.ws.send(JSON.stringify(data));
    }
  }

  disconnect() {
    if (this._reconnectTimer) clearTimeout(this._reconnectTimer);
    if (this.ws) this.ws.close();
  }

  _scheduleReconnect(onMessage) {
    if (this._reconnectAttempts >= this._maxReconnect) return;
    const delay = Math.min(1000 * Math.pow(2, this._reconnectAttempts), 30000);
    this._reconnectAttempts++;
    this._reconnectTimer = setTimeout(() => this.connect(onMessage), delay);
  }
}

// Singletons
export const api = new AuraAPI();
export const ws = new AuraWebSocket();
