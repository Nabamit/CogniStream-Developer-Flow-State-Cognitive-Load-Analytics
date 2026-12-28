import react from "@vitejs/plugin-react";
import { defineConfig } from "vite";

// "npm run dev" runs on port 5173 and passes /api calls to the Python backend.
export default defineConfig({
  plugins: [react()],
  server: { proxy: { "/api": "http://127.0.0.1:8000" } },
  build: { chunkSizeWarningLimit: 1200 },
});
