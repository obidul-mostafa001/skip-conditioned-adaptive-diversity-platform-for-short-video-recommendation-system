import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";

export default defineConfig({
  plugins: [react()],
  server: {
    port: 5173,
  },
});

if(process.env.VERCEL_ENV==="production" && !/^https:\/\//.test(process.env.VITE_API_BASE_URL || "")){
  throw new Error("Production requires VITE_API_BASE_URL with the HTTPS backend origin")
}
