# Publishing `asmwise.io` on Cloudflare Pages

This repository deploys directly through **Cloudflare Pages GitHub integration** (**Workers & Pages → Create application → Pages → Connect to Git**). GitHub Actions runs static validation only (`npm run check`) with zero deployment secrets.

---

## Cloudflare Pages Setup (Create Application → GitHub)

1. **Connect the repository**
   - In the Cloudflare Dashboard, open **Workers & Pages → Create application → Pages → Connect to Git**.
   - Select the GitHub repository **`jgarzik/asmwise.io`**.
2. **Configure build settings**
   - **Production branch:** `main`
   - **Framework preset:** `Vite` (or `None`)
   - **Build command:** `npm run build`
   - **Build output directory:** `dist`
   - **Root directory:** `/` (leave empty)
   - **Node.js version:** Automatically selected from `.nvmrc` (`24`). You can also set `NODE_VERSION=24` in Cloudflare Pages build environment variables if desired.
3. **Save and Deploy**
   - Every push to `main` builds and publishes `dist/` automatically; pull requests receive automatic preview deployments.
   - `public/_headers` is applied automatically by Cloudflare Pages to enforce security headers and CSP.
4. **Attach custom domains (`asmwise.io` & `www.asmwise.io`)**
   - Open the Pages project → **Custom domains → Set up a custom domain**.
   - Add `asmwise.io` and `www.asmwise.io`. DNS records and TLS certificates are provisioned automatically when the zone is active on Cloudflare.
5. **Add a `www` → apex 301 Redirect Rule**
   - Open the `asmwise.io` zone → **Rules → Redirect Rules → Create rule** (or use the **"Redirect from WWW to root"** template):
     - **When incoming requests match:** `Hostname` `equals` `www.asmwise.io`
     - **Type:** Dynamic → `concat("https://asmwise.io", http.request.uri.path)`
     - **Status code:** `301` · enable **Preserve query string**.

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
