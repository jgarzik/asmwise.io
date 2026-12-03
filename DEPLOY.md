# Publishing `asmwise.io` on Cloudflare (Workers Builds)

The site is deployed by Cloudflare's GitHub integration for Workers: **Workers & Pages → Create application → import a repository**. Cloudflare builds every push itself; it runs as an assets-only Worker named `asmwise-io` that serves the Vite build output. GitHub Actions only runs static validation (`npm run check`) and holds no Cloudflare secrets.

---

## How the build works

- **Configuration:** [`wrangler.jsonc`](wrangler.jsonc) at the repository root. It sets the Worker `name` (must match the Worker name in the Cloudflare dashboard, or the build fails), the `compatibility_date`, and `assets.directory: "./dist"`. There is no Worker script (`main`), so every request is served from static assets.
- **Build command** (Worker → Settings → Builds): `npm run build`.
- **Production branch** `main`: deploy command `npx wrangler deploy`. Each push publishes to production.
- **Other branches and pull requests:** Cloudflare uploads a preview build and reports it as the **"Workers Builds: asmwise-io"** check on the commit/PR.
- **Node.js version:** pinned in `.nvmrc` (`24`).
- **Headers:** `public/_headers` is copied into `dist/` and applied by Workers static assets (security headers, CSP, cache rules). Workers allow at most 100 header rules.
- **Unknown paths:** `not_found_handling: "single-page-application"` serves `index.html` instead of a bare 404.

## Custom domains (`asmwise.io` & `www.asmwise.io`)

1. Open the Worker → **Settings → Domains & Routes → Add → Custom domain**.
2. Add `asmwise.io` and `www.asmwise.io`. DNS records and certificates are created automatically when the zone is on Cloudflare.
3. Optional `www` → apex 301: in the `asmwise.io` zone, **Rules → Redirect Rules → Create rule** (or the **"Redirect from WWW to root"** template):
   - **When incoming requests match:** `Hostname` `equals` `www.asmwise.io`
   - **Type:** Dynamic → `concat("https://asmwise.io", http.request.uri.path)`
   - **Status code:** `301` · enable **Preserve query string**.

## If a Workers Build fails

Open the build log from the check's link on the PR. Common causes:

- `wrangler.jsonc` `name` differs from the Worker name in the dashboard.
- `npm run build` fails; reproduce locally with `npm ci && npm run check`.

---

## Privacy & Security Guardrails

- **No secrets in git or GitHub Actions:** `.github/workflows/ci.yml` uses `permissions: contents: read` and requires zero Cloudflare tokens or secrets.
- **Automated leak check (`scripts/check_privacy.py`):** Runs in `npm run lint`, `npm run check`, and CI. Fails if email addresses, 32-hex Cloudflare Account/Zone IDs, API tokens, hardcoded `CF_PAGES_PROJECT` values, tracked `.env`/`.dev.vars` files, or `*.pages.dev` URLs appear in the repository.
- **Zero third-party beacons:** Fonts (`Space Grotesk`, `Inter`, `JetBrains Mono`) are self-hosted via `@fontsource-variable/*` with `assetsInlineLimit: 0`, and `public/_headers` sets a strict `Content-Security-Policy`.

---

## Local Development & Validation

```bash
npm ci

# Start Vite dev server
npm run dev

# Run the complete lint, typecheck, privacy, build, and HTML validation suite
npm run check
```
