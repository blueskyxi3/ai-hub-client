const { spawnSync } = require("node:child_process");
const fs = require("node:fs");
const path = require("node:path");

const packageRoot = path.resolve(__dirname, "..");
const venvDir = path.join(packageRoot, ".venv");
const requirementsPath = path.join(packageRoot, "requirements.txt");
const python = process.env.PYTHON || "python3";

if (process.env.AIHUB_SKIP_PYTHON_INSTALL === "1") {
  console.log("Skipping Python dependency installation.");
  process.exit(0);
}

function run(command, args) {
  const result = spawnSync(command, args, {
    cwd: packageRoot,
    stdio: "inherit"
  });

  if (result.error) {
    console.error(result.error.message);
    process.exit(1);
  }

  if (result.status !== 0) {
    process.exit(result.status);
  }
}

if (!fs.existsSync(venvDir)) {
  console.log("Creating Python virtual environment for aihub-cli...");
  run(python, ["-m", "venv", venvDir]);
}

const venvPython = process.platform === "win32"
  ? path.join(venvDir, "Scripts", "python.exe")
  : path.join(venvDir, "bin", "python");

console.log("Installing Python dependencies for aihub-cli...");
run(venvPython, ["-m", "pip", "install", "--upgrade", "pip"]);
run(venvPython, ["-m", "pip", "install", "-r", requirementsPath]);
