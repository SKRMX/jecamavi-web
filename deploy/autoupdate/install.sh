#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")"
[[ $EUID -eq 0 ]] || { echo 'Run as VPS administrator'; exit 1; }
bash -n jecamavi-update
command -v docker >/dev/null
command -v git >/dev/null
command -v curl >/dev/null
command -v python3 >/dev/null
docker compose version
install -o root -g root -m 0750 jecamavi-update /usr/local/sbin/jecamavi-update
install -o root -g root -m 0644 jecamavi-update.service jecamavi-update.timer /etc/systemd/system/
systemctl daemon-reload
systemctl enable --now jecamavi-update.timer
systemctl list-timers jecamavi-update.timer --no-pager
echo 'Timer installed. Run systemctl start jecamavi-update.service to perform an initial check.'
