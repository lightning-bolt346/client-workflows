#!/bin/zsh
# Stops and removes the Autopilot services. Does not delete any job data.
for svc in web worker tunnel; do
  LABEL="com.thapa.autopilot.$svc"
  launchctl bootout "gui/$(id -u)/$LABEL" 2>/dev/null && echo "stopped $LABEL"
  rm -f "$HOME/Library/LaunchAgents/$LABEL.plist"
done
echo "Services removed. To delete the whole test platform afterwards: move the autopilot-test folder to the Trash."
