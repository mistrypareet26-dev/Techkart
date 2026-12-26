import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

// The dev server forwards API calls to FastAPI, so no CORS setup is needed.
const api = "http://127.0.0.1:8000";

export default defineConfig({
  plugins: [react()],
  server: { proxy: { "/auth": api, "/products": api, "/orders": api } },
});
