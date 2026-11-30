/** @type {import('next').NextConfig} */
// BACKEND_INTERNAL_URL  — set this in your .env or deployment config.
// NEXT_PUBLIC_API_URL   — alternative for browser-side overrides.
// RENDER_BACKEND_URL    — set in Vercel env vars to point to your Render backend.
// Falls back to localhost:8000 for local development.
const rawBackendUrl = (
  process.env.BACKEND_INTERNAL_URL ||
  process.env.NEXT_PUBLIC_API_URL ||
  process.env.RENDER_BACKEND_URL ||
  'http://localhost:8000'
)
  .trim()
  .replace(/\/+$/, '');

const backendUrl = rawBackendUrl.startsWith('http')
  ? rawBackendUrl
  : `http://${rawBackendUrl}`;

const nextConfig = {
  output: 'standalone',
  reactStrictMode: true,
  async rewrites() {
    return [
      {
        source: '/api/v1/:path*',
        destination: `${backendUrl}/api/v1/:path*`,
      },
    ];
  },
};

export default nextConfig;
