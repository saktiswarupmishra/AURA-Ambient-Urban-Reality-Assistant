import "./globals.css";

export const metadata = {
  title: "AURA — Digital Twin Dashboard",
  description:
    "Real-time 3D visualization of emotion-adaptive smart environments. Sub-200ms response to human presence, biometrics, and mood — privacy-first, edge-compute.",
  keywords: ["AURA", "Digital Twin", "Smart Environment", "Emotion AI", "IoT"],
};

export default function RootLayout({ children }) {
  return (
    <html lang="en" className="dark">
      <head>
        <link rel="preconnect" href="https://fonts.googleapis.com" />
        <link
          rel="preconnect"
          href="https://fonts.gstatic.com"
          crossOrigin="anonymous"
        />
      </head>
      <body className="overflow-hidden">{children}</body>
    </html>
  );
}
