# Nginx Reverse Proxy — TLS Cert Placement

## Directory Structure

```
deploy/nginx/
├── nginx.conf      # Main reverse proxy configuration (read-only mounted)
└── certs/          # TLS certs directory — mount read-only from host
    ├── fullchain.pem  # Full certificate chain (provided by Let's Encrypt/Cert-Manager)
    └── privkey.pem    # Private key (must match fullchain.pem)
```

## How TLS Is Enabled

1. **Port 80 is always active** — the HTTP server block runs immediately on `docker compose up`,
   proxying to the backend and serving the ACME challenge path. No certs are required for
   basic operation.

2. **To enable HTTPS:**
   a. Place your TLS certificates in `deploy/nginx/certs/`:
      - `fullchain.pem` — the full certificate chain
      - `privkey.pem` — the private key (must match `fullchain.pem`)
   b. Uncomment the `server { listen 443 ssl; ... }` block in `nginx.conf`:
      - Remove the `#` prefix from the entire `server { ... }` block
      - Ensure the `ssl_certificate` and `ssl_certificate_key` paths are correct
   c. Reload nginx:
      ```bash
      docker compose up -d nalamai-proxy  # or: nginx -s reload
      ```

3. **Certificate renewal (Let's Encrypt):**
   - The `location /.well-known/acme-challenge/` block in the HTTP server points to
     `root /etc/nginx/certs/`, which resolves to the mounted `deploy/nginx/certs/` directory.
   - Configure your ACME client (cert-manager, certbot, etc.) to write challenge files
     to that directory.
   - After cert renewal, uncomment the 443 block and reload nginx.

## Important Notes

- **Do NOT remove the `deploy/nginx/certs/` directory** — the ACME challenge root references it.
- The `443 ssl` block is **commented out by default** so that `docker compose up` succeeds
  even without TLS certs mounted. Commenting it in later is safe; leaving it commented
  while relying on HTTP-only is the supported warm-start path.
- Security headers (`X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`,
  `Referrer-Policy: strict-origin-when-cross-origin`) are applied on **both** HTTP and
  HTTPS blocks.
- `client_max_body_size 1m` limits request body size across both protocols.
- The chat streaming endpoint (`/api/chat/stream`) has `proxy_buffering off`,
  `proxy_cache off`, `proxy_read_timeout 120s`, and `chunked_transfer_encoding on`
  configured in both the HTTP and (commented) HTTPS blocks.
- No ChromaDB port is exposed externally. The ChromaDB embedded store is accessible
  only via the internal `nalamai_internal` network at `nalamai-backend:5000`.