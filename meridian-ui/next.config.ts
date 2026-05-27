import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  // Set to true (or remove) to re-enable the Next.js dev toolbar (Route / Turbopack / Preferences)
  devIndicators: false,
  experimental: {
    serverActions: { allowedOrigins: ["localhost:3000"] }
  }
};

export default nextConfig;
