# `asmwise.io`

Official website for [**asmwise**](https://github.com/jgarzik/asmwise) — a strongly typed, statically verified, zero-overhead native assembler for x86-64 and aarch64.

Built with Vite, React 19, TypeScript, Tailwind CSS v4, and self-hosted fonts. Deployed via Cloudflare Pages GitHub integration (see [DEPLOY.md](DEPLOY.md)).

## Development

Requires Node.js >= 22 (pinned to Node 24 in `.nvmrc`) and Python 3.

```bash
npm ci
npm run dev
```

## Validation & Build

```bash
# Typecheck, ESLint, Stylelint, Prettier, Knip, privacy guard, production build, and HTML validation
npm run check

# Production bundle only (output in dist/)
npm run build
```

## License

GNU General Public License v3.0 — see [LICENSE](LICENSE).
