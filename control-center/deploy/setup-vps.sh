#!/bin/bash
set -euo pipefail
cd "$(dirname "$0")/.."
umask 077
install -d -m 0750 -o root -g 10001 /var/lib/jecamavi-admin
if [ ! -e /etc/jecamavi-admin.env ]; then
  python3 server.py --configure /etc/jecamavi-admin.env
fi
chmod 600 /etc/jecamavi-admin.env
docker compose config --quiet
docker compose up -d --build
python3 collect_vps.py
# No existing Nginx configuration is replaced.
if [ ! -e /etc/nginx/sites-available/jecamavi-center ]; then
cat > /etc/nginx/sites-available/jecamavi-center <<'NGINX'
server {
  listen 80;
  server_name admin.jecamavi.com;
  access_log off;
  location /health {
    proxy_pass http://127.0.0.1:3680;
  }
  location / {
    return 503;
  }
}
NGINX
fi
if [ ! -e /etc/nginx/sites-enabled/jecamavi-center ]; then
 ln -s /etc/nginx/sites-available/jecamavi-center /etc/nginx/sites-enabled/jecamavi-center
fi
nginx -t
systemctl reload nginx
curl -fsS -H 'Host: admin.jecamavi.com' http://127.0.0.1/health
echo
echo 'Private login remains disabled over HTTP. Configure DNS and HTTPS next.'
echo 'NERVE: database names only (no user records):'
runuser -u postgres -- psql -X -At -c "SELECT datname FROM pg_database WHERE datistemplate=false ORDER BY datname;" 2>/dev/null || true
