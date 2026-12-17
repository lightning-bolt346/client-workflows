#!/bin/zsh
# Installs the three Autopilot services as per-user LaunchAgents (start at login, restart if they crash).
# Undo: ops/uninstall.sh
set -e
AP="${0:A:h:h}"
NODE="$HOME/.local/share/fnm/aliases/default/bin/node"
[[ -x "$NODE" ]] || NODE="$(readlink -f "$(command -v node)")"
LA="$HOME/Library/LaunchAgents"; mkdir -p "$LA" "$AP/logs"
PATHV="$HOME/.local/bin:$HOME/.bun/bin:$(dirname "$NODE"):/opt/homebrew/bin:/usr/local/bin:/usr/bin:/bin:/usr/sbin:/sbin"
for svc in web worker tunnel; do
  case $svc in web) SCRIPT="$AP/app/server.mjs";; worker) SCRIPT="$AP/worker/worker.mjs";; tunnel) SCRIPT="$AP/ops/tunnel.mjs";; esac
  LABEL="com.thapa.autopilot.$svc"; PL="$LA/$LABEL.plist"
  cat > "$PL" <<EOF
<?xml version="1.0" encoding="UTF-8"?>
<!DOCTYPE plist PUBLIC "-//Apple//DTD PLIST 1.0//EN" "http://www.apple.com/DTDs/PropertyList-1.0.dtd">
<plist version="1.0"><dict>
  <key>Label</key><string>$LABEL</string>
  <key>ProgramArguments</key><array><string>$NODE</string><string>$SCRIPT</string></array>
  <key>WorkingDirectory</key><string>$AP</string>
  <key>EnvironmentVariables</key><dict><key>PATH</key><string>$PATHV</string><key>HOME</key><string>$HOME</string></dict>
  <key>RunAtLoad</key><true/>
  <key>KeepAlive</key><true/>
  <key>ThrottleInterval</key><integer>10</integer>
  <key>ProcessType</key><string>Interactive</string>
  <key>StandardOutPath</key><string>$AP/logs/$svc.log</string>
  <key>StandardErrorPath</key><string>$AP/logs/$svc.log</string>
</dict></plist>
EOF
  launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null || true
  launchctl bootstrap "gui/$(id -u)" "$PL"
  echo "loaded $LABEL"
done
