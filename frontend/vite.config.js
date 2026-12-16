import { fileURLToPath } from "node:url";
import { defineConfig, transformWithEsbuild } from "vite";
import react from "@vitejs/plugin-react";

const srcDir = fileURLToPath(new URL("./src", import.meta.url));

// The sandbox exposes one public port; the API lives on a companion port.
const APP_PORT = Number(process.env.APP_PORT || process.env.PORT || 3001);
const BACKEND_PORT = Number(process.env.BACKEND_PORT || APP_PORT + 100);

// The supplied source is CRA-style: JSX written inside .js files.
// Compile those with esbuild before the React plugin runs.
const jsxInJs = {
  name: "domusgrex-jsx-in-js",
  enforce: "pre",
  async transform(code, id) {
    const file = id.split("?")[0].replace(/\\/g, "/");
    const normalizedSrcDir = srcDir.replace(/\\/g, "/");
    if (file.includes("/node_modules/")) return null;
    if (!file.startsWith(`${normalizedSrcDir}/`) || !file.endsWith(".js")) return null;
    return transformWithEsbuild(code, file, {
      loader: "jsx",
      jsx: "automatic",
      sourcemap: true,
    });
  },
};

export default defineConfig({
  plugins: [jsxInJs, react()],
  resolve: {
    alias: { "@": srcDir },
    extensions: [".js", ".jsx", ".json"],
  },
  // Dev-time dependency scanning reads entries with plain esbuild; teach it the
  // same .js-contains-JSX rule so `vite` and `vite build` agree.
  optimizeDeps: {
    esbuildOptions: {
      loader: { ".js": "jsx" },
    },
  },
  // Legacy admin pages still read process.env.REACT_APP_BACKEND_URL; keep them
  // on same-origin /api without editing those files.
  define: {
    "process.env.REACT_APP_BACKEND_URL": JSON.stringify(""),
    "process.env.NODE_ENV": JSON.stringify(process.env.NODE_ENV || "production"),
  },
  server: {
    host: true,
    port: APP_PORT,
    strictPort: true,
    proxy: {
      "/api": { target: `http://127.0.0.1:${BACKEND_PORT}`, changeOrigin: false },
      "/blog": { target: `http://127.0.0.1:${BACKEND_PORT}`, changeOrigin: false },
      "/site": { target: `http://127.0.0.1:${BACKEND_PORT}`, changeOrigin: false },
    },
  },
  preview: {
    host: true,
    port: APP_PORT,
    strictPort: true,
  },
  build: {
    outDir: "dist",
    emptyOutDir: true,
    sourcemap: false,
    target: "es2020",
    rollupOptions: {
      output: {
        manualChunks(id) {
          if (!id.includes("node_modules")) return undefined;
          if (id.includes("framer-motion") || id.includes("motion-dom") || id.includes("motion-utils")) return "motion";
          if (id.includes("lucide-react")) return "icons";
          if (id.includes("react-router") || id.includes("@remix-run/router")) return "router";
          return undefined;
        },
      },
    },
  },
});
