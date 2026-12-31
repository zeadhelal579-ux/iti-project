import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// In dev, the browser talks to localhost:5173 and Vite forwards the API paths to the backend,
// so the code uses the same relative URLs in development and production (no CORS needed).
// Note: this proxy only exists for `npm run dev`, not for `vite preview`.
const API = "http://localhost:8000";

export default defineConfig({
  plugins: [react()],
  server: {
    proxy: { "/predict": API, "/locations": API, "/health": API },
  },
});
