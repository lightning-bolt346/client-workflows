#!/bin/zsh
# Travel mode OFF: back to normal Mac sleep (1 min, like before).
sudo pmset -a sleep 1 autorestart 0 && launchctl bootout gui/$(id -u)/com.thapa.autopilot.awake 2>/dev/null; echo "Travel mode OFF"
