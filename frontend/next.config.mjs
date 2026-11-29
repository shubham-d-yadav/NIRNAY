/** @type {import('next').NextConfig} */
const rawBackendUrl = (
  process.env.BACKEND_INTERNAL_URL ||
  process.env.NEXT_PUBLIC_API_URL ||
  (process.env.VERCEL === '1'
    ? 'https://nirnay-hdx9.onrender.com'
    : 'http://localhost:8000')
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
