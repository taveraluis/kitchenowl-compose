# KitchenOwl on the mini

Use Docker Compose with the pinned upstream all-in-one image and persistent SQLite and uploads in the data volume. The image provides its own health check.

1. Generate a local secret with `(umask 077; echo "JWT_SECRET_KEY=$(openssl rand -hex 48)" > .env)` on a fresh installation only.
2. Run `docker compose config --quiet && docker compose up -d`. Complete administrator setup on localhost port 8080. Verify GET /api/onboarding returns false.
3. Add `BIND_ADDRESS=0.0.0.0` to .env and repeat step 2's Compose commands. This exposes unencrypted HTTP to all reachable IPv4 networks. Keep registration closed.
4. Run `tailscale serve --bg --https=8080 http://127.0.0.1:8080`. Verify HTTPS, onboarding and `docker compose ps`. Use HTTPS for sign-in.
5. Luis manages Cloudflare separately. Use HTTP origin 127.0.0.1 port 8080 on this host. Once the tunnel is ready, set FRONT_URL in .env to the full public HTTPS origin without a trailing slash. Validate and apply with the Compose commands in step 2.

Back up the stopped data volume and .env securely before upgrades. To withdraw, run `tailscale serve --https=8080 off` and `docker compose down`. Preserve the volume. Restore matching data before reverting a schema migration.
