import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// In dev, /api and /health go to the local backend so the browser uses one
// origin (no CORS, and the session and csrf_token cookies just work).
const BACKEND = "http://127.0.0.1:8001";

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: {
      "/api": BACKEND,
      "/health": BACKEND,
    },
  },
});
