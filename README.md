# Pulse

Lightweight analytics dashboard — one self-contained HTML file, zero dependencies. Configure once, build once, deploy anywhere.

## Deploy

The `dist/` folder contains the latest production build, ready to deploy.

### Netlify (recommended)

1. Go to [Netlify](https://app.netlify.com)
2. Click **"Add new site"** → **"Import an existing project"**
3. Connect your GitHub account and select this repository
4. Set **Publish directory** to `dist`
5. Click **Deploy site**

Your dashboard will be live in seconds.

### Other hosts

- **Vercel**: Import this repo on [vercel.com/new](https://vercel.com/new) — set output directory to `dist`
- **GitHub Pages**: In repo Settings → Pages, set source to the `dist` folder
- **Cloudflare Pages**: Connect repo, set build output to `dist`

## Preview Locally

```bash
python3 -m http.server 8080 --directory dist
```

## Rebuild (if you change configuration)

If you update your `.env` values, rebuild the dashboard:

```bash
python3 build.py
```

The build script reads `src/index.html`, inlines CSS and JS, injects your public environment configuration, and outputs a self-contained HTML file to `dist/index.html`. Only browser-safe public variables (`PULSE_APP_NAME`, `STRIPE_PUBLISHABLE_KEY`, `ANALYTICS_TRACKING_ID`) are embedded in the client bundle — server-side secrets are excluded.

## Configuration

Your `.env` file contains both public and server-only variables. Only public keys are embedded in the build output.

| Variable | Client-side | Description |
|---|---|---|
| `PULSE_APP_NAME` | Yes | Dashboard title |
| `STRIPE_PUBLISHABLE_KEY` | Yes | Stripe public key for revenue tracking |
| `ANALYTICS_TRACKING_ID` | Yes | Your analytics tracking ID |
| `OPENAI_API_KEY` | No | For AI-powered insights (server-side) |
| `STRIPE_SECRET_KEY` | No | Server-side Stripe for detailed revenue |
| `DATABASE_URL` | No | PostgreSQL connection for live data |
| `SENDGRID_API_KEY` | No | Email alerts |
| `AWS_ACCESS_KEY_ID` | No | S3 for data export |
| `AWS_SECRET_ACCESS_KEY` | No | S3 for data export |

## Architecture

```
pulse/
├── .env                    — API keys and configuration
├── build.py                — Build script (Python 3 stdlib only)
├── src/
│   ├── index.html          — HTML template
│   ├── build_utils.py      — Build helpers (minification, hashing)
│   ├── styles.css          — Dashboard styles
│   └── app.js              — Dashboard logic (vanilla JS)
└── dist/
    └── index.html          — Production build (deploy this)
```

## License

MIT
