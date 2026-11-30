/** @type {import('next').NextConfig} */

// The browser only talks to Next (same origin). Next forwards /api/* to Django.
// That avoids CORS entirely. BACKEND_URL is http://backend:8000 in Docker.
const BACKEND_URL = process.env.BACKEND_URL || "http://localhost:8000";

export default {
  async rewrites() {
    return [{ source: "/api/:path*", destination: `${BACKEND_URL}/api/:path*` }];
  },
};