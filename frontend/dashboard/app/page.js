"use client";

import { useEffect, useState } from "react";
import useAuraStore from "./store/useAuraStore";
import Sidebar from "./components/Sidebar";
import Viewport3D from "./components/Viewport3D";
import AnalyticsPanel from "./components/AnalyticsPanel";
import TopBar from "./components/TopBar";
import EventFeed from "./components/EventFeed";
import LoadingScreen from "./components/LoadingScreen";

export default function Home() {
  const [isLoaded, setIsLoaded] = useState(false);
  const tick = useAuraStore((s) => s.tick);
  const connectBackend = useAuraStore((s) => s.connectBackend);
  const disconnectBackend = useAuraStore((s) => s.disconnectBackend);

  // Connect to backend on mount
  useEffect(() => {
    connectBackend();
    return () => disconnectBackend();
  }, [connectBackend, disconnectBackend]);

  // Simulation loop — tick every second
  useEffect(() => {
    const interval = setInterval(() => tick(), 1000);
    return () => clearInterval(interval);
  }, [tick]);

  // Loading screen
  useEffect(() => {
    const timer = setTimeout(() => setIsLoaded(true), 2200);
    return () => clearTimeout(timer);
  }, []);

  if (!isLoaded) return <LoadingScreen />;

  return (
    <div className="flex flex-col h-screen w-screen overflow-hidden bg-aura-bg">
      <TopBar />
      <div className="flex flex-1 overflow-hidden">
        <Sidebar />
        <main className="flex-1 relative overflow-hidden">
          <Viewport3D />
          <EventFeed />
        </main>
        <AnalyticsPanel />
      </div>
    </div>
  );
}
