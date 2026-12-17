#!/bin/zsh
# Travel mode ON: Mac never sleeps (screen may), restarts itself after a power cut. Asks for your Mac password once.
sudo pmset -a sleep 0 disksleep 0 autorestart 1 womp 1 && launchctl bootstrap gui/$(id -u) ~/Library/LaunchAgents/com.thapa.autopilot.awake.plist 2>/dev/null; echo "Travel mode ON"
