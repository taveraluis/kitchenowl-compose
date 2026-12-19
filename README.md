# KitchenOwl on the mini

Use Docker Compose with the pinned upstream all-in-one image and persistent SQLite and uploads in the data volume. The image provides its own health check.

1. Generate a local secret with `(umask 077; echo "JWT_SECRET_KEY=$(openssl rand -hex 48)" > .env)` on a fresh installation only.
2. Run `docker compose config --quiet && docker compose up -d`. Complete administrator setup on localhost port 8080. Verify GET /api/onboarding returns false.
3. Add `BIND_ADDRESS=0.0.0.0` to .env and repeat step 2's Compose commands. This exposes unencrypted HTTP to all reachable IPv4 networks. Keep registration closed.
4. Run `tailscale serve --bg --https=8080 http://127.0.0.1:8080`. Verify HTTPS, onboarding and `docker compose ps`. Use HTTPS for sign-in.
5. Luis manages Cloudflare separately. Use HTTP origin 127.0.0.1 port 8080 on this host. Once the tunnel is ready, set FRONT_URL in .env to the full public HTTPS origin without a trailing slash. Validate and apply with the Compose commands in step 2.

Back up the stopped data volume and .env securely before upgrades. To withdraw, run `tailscale serve --https=8080 off` and `docker compose down`. Preserve the volume. Restore matching data before reverting a schema migration.

## Optional MCP access

Set `KITCHENOWL_MCP_ENABLED=true` in the ignored .env and recreate the service. This exposes the authenticated /mcp route on every existing origin, including any public proxy. Confirm unauthenticated POSTs are rejected. On macOS, if Tailscale already holds the same port, temporarily release only that Serve listener, start Compose first and immediately restore the same route.

Use a distinct KitchenOwl long-lived token per client. These inherit the account's permissions. Store each as a unique generic password in Keychain, never in Git. For HTTP clients use the HTTPS /mcp endpoint with a bearer header resolved at runtime. For stdio clients on macOS run Python 3 with kitchenowl_stdio.py, the trusted HTTPS /mcp URL and Keychain service label as arguments. Keep client configuration and the script writable only by the owner. This adapter targets KitchenOwl's JSON responses. Verify initialize, tools/list and list_households without changing data.

To disconnect, remove the client entry, revoke its token in KitchenOwl and delete its Keychain entry. To disable the endpoint unset the flag and recreate the service.
