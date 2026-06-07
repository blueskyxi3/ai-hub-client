#!/usr/bin/env node

const { spawn } = require("node:child_process");
const fs = require("node:fs");
const path = require("node:path");

const args = process.argv.slice(2);

if (args.length === 0 || args.includes("--help") || args.includes("-h")) {
  printHelp();
  process.exit(0);
}

const packageRoot = path.resolve(__dirname, "..");
const bundledPython = process.platform === "win32"
  ? path.join(packageRoot, ".venv", "Scripts", "python.exe")
  : path.join(packageRoot, ".venv", "bin", "python");
const python = process.env.PYTHON || (fs.existsSync(bundledPython) ? bundledPython : "python3");
const pythonPath = process.env.PYTHONPATH
  ? `${packageRoot}${path.delimiter}${process.env.PYTHONPATH}`
  : packageRoot;
const child = spawn(python, ["-m", "aihub_cli", ...args], {
  stdio: "inherit",
  env: {
    ...process.env,
    PYTHONPATH: pythonPath
  }
});

child.on("exit", (code, signal) => {
  if (signal) {
    process.kill(process.pid, signal);
    return;
  }

  process.exit(code || 0);
});

child.on("error", (error) => {
  console.error(`Failed to start Python runtime: ${error.message}`);
  process.exit(1);
});

function printHelp() {
  console.log(`Usage:
  aihub-cli start --config config.yaml
  aihub-cli start --port 8080 --api-key sk-local --ark-base-url http://127.0.0.1:3000/v1

Environment:
  AIHUB_CONFIG        Optional YAML config file path
  AIHUB_API_KEY       Local proxy API key
  ARK_BASE_URL        Volcengine Ark or Ark-compatible proxy base URL
  ARK_API_KEY         Volcengine Ark API key
  ARK_ENCRYPTED       Whether to set x-is-encrypted=true, defaults to true
  HOST                Listen host, defaults to 127.0.0.1
  PORT                Listen port, defaults to 8080
`);
}
