# Jecamavi VPS deployment
The corporate site is independent from the private Control Center.
Build using docker compose build, then docker compose up -d on a trusted Docker host.
The default binding is loopback port 3690; use an isolated HTTPS reverse proxy after verifying that the port is free. Do not expose the port publicly.
Before DNS cutover verify HTTPS on a staging hostname, page routes, /api/health, SMTP contact delivery, redirects, and all motion files. Preserve existing MX/TXT and other DNS records. Keep the current hosting deployment as rollback.
Store SMTP configuration only in the VPS runtime environment, never in Git. The contact form requires SMTP_USER, SMTP_PASS, SMTP_TO_PROYECTOS, SMTP_TO_SOPORTE, SMTP_TO_FACTURAS, SMTP_TO_LEGAL (and optional SMTP_HOST/PORT).
The Docker Manager on Hostinger cannot build Dockerfiles. Its staging alternative uses the official Node image and a fixed GitHub commit, builds within the container with resource limits, and caches the result in a named volume. This is a temporary alternative to a prebuilt immutable OCI image.
