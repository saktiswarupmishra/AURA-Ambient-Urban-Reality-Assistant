"use client";

import { useRef, useMemo, useState } from "react";
import { Canvas, useFrame } from "@react-three/fiber";
import { OrbitControls, Float, Html } from "@react-three/drei";
import * as THREE from "three";
import useAuraStore from "../store/useAuraStore";

export default function Viewport3D() {
  const selectedZoneId = useAuraStore((s) => s.selectedZoneId);

  return (
    <div className="absolute inset-0">
      {/* Gradient overlay edges */}
      <div className="absolute inset-0 pointer-events-none z-10">
        <div className="absolute top-0 left-0 right-0 h-16 bg-gradient-to-b from-aura-bg/60 to-transparent" />
        <div className="absolute bottom-0 left-0 right-0 h-16 bg-gradient-to-t from-aura-bg/60 to-transparent" />
      </div>

      {/* Scene label */}
      <div className="absolute top-4 left-4 z-20 flex items-center gap-2">
        <div className="stat-pill flex items-center gap-1.5">
          <div className="w-1.5 h-1.5 rounded-full bg-aura-emerald animate-pulse" />
          <span className="text-[10px] text-aura-text-muted font-mono">
            LIVE 3D • 30fps
          </span>
        </div>
      </div>

      <Canvas
        camera={{ position: [18, 14, 18], fov: 45 }}
        gl={{ antialias: true, alpha: true, powerPreference: "high-performance" }}
        dpr={[1, 2]}
      >
        <color attach="background" args={["#06080f"]} />
        <fog attach="fog" args={["#06080f", 30, 60]} />

        {/* Lighting */}
        <ambientLight intensity={0.35} />
        <directionalLight position={[10, 15, 10]} intensity={0.4} color="#e0e8ff" />
        <pointLight position={[-8, 8, -8]} intensity={0.3} color="#00d4ff" />
        <pointLight position={[8, 8, 8]} intensity={0.2} color="#8b5cf6" />

        {/* Scene content */}
        <AuraScene selectedZoneId={selectedZoneId} />

        {/* Controls */}
        <OrbitControls
          enableDamping
          dampingFactor={0.05}
          minDistance={10}
          maxDistance={45}
          maxPolarAngle={Math.PI / 2.1}
          autoRotate
          autoRotateSpeed={0.3}
        />
      </Canvas>
    </div>
  );
}

function AuraScene({ selectedZoneId }) {
  return (
    <group>
      {/* Grid Floor */}
      <GridFloor />

      {/* Building zones */}
      <ZoneBlocks selectedZoneId={selectedZoneId} />

      {/* Floating particles */}
      <FloatingParticles />

      {/* Central core */}
      <AuraCore />
    </group>
  );
}

// ─── Grid Floor ─────────────────────────────────────────────────
function GridFloor() {
  const gridRef = useRef();

  useFrame(({ clock }) => {
    if (gridRef.current) {
      gridRef.current.material.opacity = 0.15 + Math.sin(clock.elapsedTime * 0.5) * 0.03;
    }
  });

  return (
    <group>
      <gridHelper
        ref={gridRef}
        args={[40, 40, "#1a2740", "#0d1a2d"]}
        position={[0, -0.01, 0]}
      />
      {/* Ground plane glow */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} position={[0, -0.02, 0]}>
        <planeGeometry args={[40, 40]} />
        <meshBasicMaterial color="#0a0f1a" transparent opacity={0.8} />
      </mesh>
    </group>
  );
}

// ─── Zone Blocks ────────────────────────────────────────────────
function ZoneBlocks({ selectedZoneId }) {
  const zones = useAuraStore((s) => s.zones);

  return (
    <group>
      {zones.map((zone) => (
        <ZoneBox
          key={zone.id}
          zone={zone}
          isSelected={zone.id === selectedZoneId}
        />
      ))}
    </group>
  );
}

function ZoneBox({ zone, isSelected }) {
  const meshRef = useRef();
  const glowRef = useRef();
  const selectZone = useAuraStore((s) => s.selectZone);
  const [hovered, setHovered] = useState(false);

  const color = useMemo(() => new THREE.Color(zone.color), [zone.color]);
  const emissiveIntensity = isSelected ? 0.4 : hovered ? 0.25 : 0.12;

  useFrame(({ clock }) => {
    if (meshRef.current) {
      const targetY = zone.position[1] + (isSelected ? 0.3 : 0);
      meshRef.current.position.y +=
        (targetY - meshRef.current.position.y) * 0.05;

      meshRef.current.material.emissiveIntensity =
        emissiveIntensity + Math.sin(clock.elapsedTime * 2 + zone.position[0]) * 0.03;
    }

    if (glowRef.current) {
      glowRef.current.material.opacity = isSelected
        ? 0.15 + Math.sin(clock.elapsedTime * 3) * 0.05
        : 0.05;
    }
  });

  return (
    <group position={zone.position}>
      {/* Main box */}
      <mesh
        ref={meshRef}
        onClick={() => selectZone(zone.id)}
        onPointerOver={() => setHovered(true)}
        onPointerOut={() => setHovered(false)}
      >
        <boxGeometry args={zone.size} />
        <meshStandardMaterial
          color={color}
          transparent
          opacity={isSelected ? 0.35 : 0.2}
          emissive={color}
          emissiveIntensity={emissiveIntensity}
          roughness={0.3}
          metalness={0.1}
        />
      </mesh>

      {/* Wireframe overlay */}
      <mesh>
        <boxGeometry args={zone.size} />
        <meshBasicMaterial
          color={color}
          wireframe
          transparent
          opacity={isSelected ? 0.5 : 0.15}
        />
      </mesh>

      {/* Ground glow */}
      <mesh
        ref={glowRef}
        rotation={[-Math.PI / 2, 0, 0]}
        position={[0, -zone.size[1] / 2 + 0.01, 0]}
      >
        <planeGeometry args={[zone.size[0] + 1, zone.size[2] + 1]} />
        <meshBasicMaterial color={color} transparent opacity={0.05} />
      </mesh>

      {/* Label */}
      <Html
        position={[0, zone.size[1] / 2 + 0.6, 0]}
        center
        distanceFactor={12}
        style={{ pointerEvents: "none" }}
      >
        <div
          style={{
            color: zone.color,
            fontSize: "14px",
            fontWeight: 700,
            fontFamily: "Inter, sans-serif",
            textShadow: `0 0 10px ${zone.color}60, 0 2px 4px rgba(0,0,0,0.8)`,
            whiteSpace: "nowrap",
            userSelect: "none",
          }}
        >
          {zone.name}
        </div>
      </Html>

      {/* Occupancy dots */}
      <OccupancyDots zone={zone} />
    </group>
  );
}

// ─── Occupancy Dots (anonymous presence) ────────────────────────
function OccupancyDots({ zone }) {
  const dots = useMemo(() => {
    const result = [];
    for (let i = 0; i < Math.min(zone.occupancy, 20); i++) {
      result.push({
        x: (Math.random() - 0.5) * (zone.size[0] - 0.5),
        z: (Math.random() - 0.5) * (zone.size[2] - 0.5),
        speed: 0.5 + Math.random() * 1.5,
        offset: Math.random() * Math.PI * 2,
      });
    }
    return result;
  }, [zone.occupancy, zone.size]);

  return (
    <group position={[0, -zone.size[1] / 2 + 0.3, 0]}>
      {dots.map((dot, i) => (
        <OccupantDot key={i} dot={dot} color={zone.color} />
      ))}
    </group>
  );
}

function OccupantDot({ dot, color }) {
  const ref = useRef();

  useFrame(({ clock }) => {
    if (ref.current) {
      ref.current.position.x =
        dot.x + Math.sin(clock.elapsedTime * dot.speed + dot.offset) * 0.3;
      ref.current.position.z =
        dot.z + Math.cos(clock.elapsedTime * dot.speed * 0.7 + dot.offset) * 0.3;
    }
  });

  return (
    <mesh ref={ref} position={[dot.x, 0, dot.z]}>
      <sphereGeometry args={[0.12, 8, 8]} />
      <meshStandardMaterial
        color={color}
        emissive={color}
        emissiveIntensity={0.8}
        transparent
        opacity={0.7}
      />
    </mesh>
  );
}

// ─── AURA Core (central hologram) ───────────────────────────────
function AuraCore() {
  const coreRef = useRef();
  const ringRef = useRef();

  useFrame(({ clock }) => {
    if (coreRef.current) {
      coreRef.current.rotation.y = clock.elapsedTime * 0.3;
      coreRef.current.rotation.x = Math.sin(clock.elapsedTime * 0.2) * 0.1;
    }
    if (ringRef.current) {
      ringRef.current.rotation.z = clock.elapsedTime * 0.5;
    }
  });

  return (
    <Float speed={2} rotationIntensity={0.2} floatIntensity={0.5}>
      <group position={[0, 5, 0]}>
        {/* Inner core */}
        <mesh ref={coreRef}>
          <octahedronGeometry args={[0.6, 0]} />
          <meshStandardMaterial
            color="#00d4ff"
            emissive="#00d4ff"
            emissiveIntensity={0.6}
            transparent
            opacity={0.8}
            roughness={0}
            metalness={0.5}
          />
        </mesh>

        {/* Outer ring */}
        <mesh ref={ringRef}>
          <torusGeometry args={[1.2, 0.03, 16, 64]} />
          <meshStandardMaterial
            color="#8b5cf6"
            emissive="#8b5cf6"
            emissiveIntensity={0.5}
            transparent
            opacity={0.6}
          />
        </mesh>

        {/* Second ring */}
        <mesh rotation={[Math.PI / 3, 0, 0]}>
          <torusGeometry args={[1.5, 0.02, 16, 64]} />
          <meshStandardMaterial
            color="#ec4899"
            emissive="#ec4899"
            emissiveIntensity={0.4}
            transparent
            opacity={0.4}
          />
        </mesh>
      </group>
    </Float>
  );
}

// ─── Floating Particles ─────────────────────────────────────────
function FloatingParticles() {
  const particlesRef = useRef();

  const particles = useMemo(() => {
    const count = 200;
    const positions = new Float32Array(count * 3);
    const colors = new Float32Array(count * 3);

    const palette = [
      new THREE.Color("#00d4ff"),
      new THREE.Color("#8b5cf6"),
      new THREE.Color("#ec4899"),
      new THREE.Color("#10b981"),
    ];

    for (let i = 0; i < count; i++) {
      positions[i * 3] = (Math.random() - 0.5) * 40;
      positions[i * 3 + 1] = Math.random() * 20;
      positions[i * 3 + 2] = (Math.random() - 0.5) * 40;

      const c = palette[Math.floor(Math.random() * palette.length)];
      colors[i * 3] = c.r;
      colors[i * 3 + 1] = c.g;
      colors[i * 3 + 2] = c.b;
    }

    return { positions, colors };
  }, []);

  useFrame(({ clock }) => {
    if (particlesRef.current) {
      const positions = particlesRef.current.geometry.attributes.position.array;
      for (let i = 0; i < positions.length / 3; i++) {
        positions[i * 3 + 1] += Math.sin(clock.elapsedTime * 0.3 + i * 0.1) * 0.003;
        if (positions[i * 3 + 1] > 20) positions[i * 3 + 1] = 0;
      }
      particlesRef.current.geometry.attributes.position.needsUpdate = true;
    }
  });

  return (
    <points ref={particlesRef}>
      <bufferGeometry>
        <bufferAttribute
          attach="attributes-position"
          count={particles.positions.length / 3}
          array={particles.positions}
          itemSize={3}
        />
        <bufferAttribute
          attach="attributes-color"
          count={particles.colors.length / 3}
          array={particles.colors}
          itemSize={3}
        />
      </bufferGeometry>
      <pointsMaterial size={0.08} vertexColors transparent opacity={0.6} sizeAttenuation />
    </points>
  );
}
