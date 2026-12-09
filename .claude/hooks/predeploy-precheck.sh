#!/bin/bash

# PreToolUse hook (matcher: Bash) for Claude Code
#
# Before any deploy-related shell command, runs the frontend production build
# (npm run build in client/). If the build fails, the command is blocked
# (exit 2) and the build errors are sent back to Claude.
#
# Deploy-related commands, checked per segment of a compound command
# (split on && || ; | and newlines), after stripping leading VAR=value pairs:
#   git [global options] push            e.g. git push, git -C repo push origin main
#   npm|pnpm|yarn|bun ... run build      e.g. npm run build, npm --prefix client run build
#   yarn|pnpm|bun build
#   npm|pnpm|yarn|bun ... run deploy[:x] e.g. npm run deploy, npm run deploy:prod
#   <tool> deploy                        e.g. vercel deploy, netlify deploy, firebase deploy
#   a command whose name contains "deploy"  e.g. ./deploy.sh, scripts/deploy-prod.sh
#
# Anything else exits 0 immediately, so ordinary Bash calls are not slowed down.
#
# Exit codes: 0 = allow, 2 = block (stderr is shown to Claude).

PROJECT_DIR="${CLAUDE_PROJECT_DIR:-$(cd "$(dirname "$0")/../.." && pwd)}"
CLIENT_DIR="$PROJECT_DIR/client"

INPUT=$(cat)

if ! command -v node >/dev/null 2>&1; then
    # Cannot parse the input or run the build without Node; do not block, but say so.
    echo '{"systemMessage": "predeploy-precheck: node not found, pre-deploy build check skipped"}'
    exit 0
fi

# Prints the matched segment if the command is deploy-related, nothing otherwise.
MATCH=$(printf '%s' "$INPUT" | node -e '
let raw = "";
process.stdin.on("data", d => raw += d).on("end", () => {
  let cmd = "";
  try { cmd = (JSON.parse(raw).tool_input || {}).command || ""; } catch { return; }
  const rules = [
    /^git(\s+(-C|-c)\s+\S+|\s+-\S+)*\s+push\b/,
    /^(npm|pnpm|yarn|bun)\b.*\brun\s+build\b/,
    /^(yarn|pnpm|bun)\s+build\b/,
    /^(npm|pnpm|yarn|bun)\b.*\brun\s+deploy(:\S+)?\b/,
    /^\S+\s+deploy\b/,
    /^\S*deploy\S*(\s|$)/
  ];
  for (let seg of cmd.split(/&&|\|\||[;|\n]/)) {
    seg = seg.trim().replace(/^(\w+=\S*\s+)+/, "");
    if (rules.some(r => r.test(seg))) { process.stdout.write(seg); return; }
  }
});
')

if [ -z "$MATCH" ]; then
    exit 0
fi

if [ ! -d "$CLIENT_DIR" ]; then
    echo "predeploy-precheck: blocked \"$MATCH\": client directory not found at $CLIENT_DIR" >&2
    exit 2
fi

if [ ! -d "$CLIENT_DIR/node_modules" ]; then
    echo "predeploy-precheck: blocked \"$MATCH\": client dependencies are not installed." >&2
    echo "Run: cd client && npm install, then retry." >&2
    exit 2
fi

BUILD_OUTPUT=$(cd "$CLIENT_DIR" && npm run build 2>&1)
BUILD_STATUS=$?

if [ $BUILD_STATUS -ne 0 ]; then
    {
        echo "predeploy-precheck: blocked \"$MATCH\" because the frontend build failed (npm run build in client/, exit $BUILD_STATUS)."
        echo "Fix the build errors below, then retry the command."
        echo "----- last 40 lines of build output -----"
        printf '%s\n' "$BUILD_OUTPUT" | tail -n 40
    } >&2
    exit 2
fi

echo "{\"systemMessage\": \"predeploy-precheck: frontend build passed, allowing deploy-related command\"}"
exit 0
