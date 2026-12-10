import type { NextConfig } from "next";

// Same-origin API calls: the browser asks this app, which forwards to FastAPI.
// Rewrites are fixed at build time, so set API_URL before `next build`.
const apiUrl = process.env.API_URL ?? "http://localhost:8000";

const nextConfig: NextConfig = {
  output: "standalone", // the small server that the Docker image runs
  async rewrites() {
    return [{ source: "/api/v1/:path*", destination: `${apiUrl}/api/v1/:path*` }];
  },
};

export default nextConfig;
