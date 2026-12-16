# Production deployment checklist

These templates are not installed automatically. Do not publish before reviewing the host's existing reverse proxy, free port and TLS configuration.

- Confirm target VPS and existing vhosts using an authorized SSH session; do not add root SSH keys or change any application service merely to deploy this panel.
- Run the existing tests on the checked-out feature/control-center branch. Copy only control-center to /opt/jecamavi-admin, root-owned and not writable by the service user.
- Create a dedicated system account and private data directory. The service reads snapshots only; each independent collector writes atomic snapshots with narrowly scoped permissions. No real data, logs, credentials or environment files go in GitHub.
- Generate /etc/jecamavi-admin.env using server.py --configure on the VPS as root. Keep file mode 0600.
- Install jecamavi-admin.service, run systemd-analyze verify, then start and check http://127.0.0.1:3680/health. Check /api/overview and /api/users return 403 without a session.
- Inspect Folio's real schema before scheduling the existing collector. For other apps, verify their administrative-account schemas independently. Never copy patient information, medical records, agenda notes, GPS history or payment details.
- Confirm DNS and TLS only after local smoke tests. Use the Nginx example only on an Nginx host; on Traefik use an equivalent isolated router and TLS. Test valid login, logout, mobile layout, source freshness, and unavailable metrics.
- RevenueCat: verify which project contains each real app and its production metrics. Duplicate project names are not reliable identifiers. Do not combine metrics across projects unless their populations and reporting periods are understood. Keep unknown data null.
- Rollback: stop and disable only jecamavi-admin, remove only its reverse proxy configuration and DNS record if created; retain the private snapshots according to the retention policy. Do not restart or change unrelated applications.
