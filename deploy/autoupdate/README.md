# Jecamavi release updates

One-time administrator installation from the reviewed main branch:
```sh
cd /opt/jecamavi-web
git pull --ff-only origin main
bash deploy/autoupdate/install.sh
systemctl start jecamavi-update.service
```

A systemd timer checks two fixed GitHub branches every five minutes after the previous run finishes: main for the corporate web, feature/control-center for the private panel. The panel is skipped until its separate initial installation is complete. No inbound webhook, remote shell, GitHub runner, SSH key, or application secrets are exposed.

Each candidate is built from a Git archive in a private temporary directory, tagged with its commit, and activated only after a successful build. The previous running image is tagged for rollback. The health gate checks the appropriate loopback endpoint and, for the private panel, unauthenticated /api/users must return 403. Failed revisions are held until a different commit arrives or an administrator runs the updater with --retry. The original compose file and runtime environment remain in their established deployment directories. Changes to compose, proxy, database migrations or collector code require a separate reviewed administrative deployment. A local HTTP health check is not an exhaustive functional or security test.

The updater is installed as a root-owned, fixed-purpose systemd service; the Docker build context comes from branches trusted by the administrator. Protect both branches, limit write permissions and review changes before pushing. Do not add unrelated projects or execute GitHub-supplied shell scripts on the host. The script itself is not automatically replaced from GitHub.

Status: systemctl status jecamavi-update.timer; journalctl -u jecamavi-update.service -n 80 --no-pager.
Pause automatic updates: systemctl disable --now jecamavi-update.timer.
Manual retry after diagnosing a failed revision: /usr/local/sbin/jecamavi-update --retry.
Image cleanup is deliberately not automated because other apps share the Docker daemon. Retained images must be reviewed periodically.
