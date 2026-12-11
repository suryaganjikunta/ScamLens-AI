const api = process.env.API_URL || "http://127.0.0.1:8000";
const headers = [
  { key: "X-Content-Type-Options", value: "nosniff" },
  { key: "X-Frame-Options", value: "DENY" },
  { key: "Referrer-Policy", value: "no-referrer" },
];
export default {
  async headers() { return [{ source: "/:path*", headers }]; },
  async rewrites() { return [{ source: "/api/:path*", destination: `${api}/api/:path*` }]; },
};
