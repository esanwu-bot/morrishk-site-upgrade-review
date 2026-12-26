import react from "@vitejs/plugin-react";
import { fileURLToPath } from "node:url";
import { defineConfig } from "vitest/config";

export default defineConfig({
  plugins: [react()],
  resolve: {
    alias: {
      "@": fileURLToPath(new URL("./src", import.meta.url)),
    },
  },
  test: {
    environment: "jsdom",
    include: ["src/**/*.test.{ts,tsx}"],
    globals: true,
    // next-intl 是 ESM 包，externalize 后 Node 无法解析其内部 `next/navigation` 引用；
    // inline 交给 Vite 解析，测试与 Next 运行时用同一套模块。
    server: {
      deps: {
        inline: ["next-intl"],
      },
    },
  },
});
