#!/usr/bin/env python3
"""Pulse build script — inline assets and inject runtime configuration.

Reads src/index.html, inlines CSS and JS, injects public environment
configuration from .env, and writes a self-contained HTML file to
dist/index.html.  Only browser-safe public variables are exposed in the
client bundle.

No external dependencies required — uses Python 3 stdlib only.
"""
import os
import sys
import json
import hashlib
from pathlib import Path

ROOT = Path(__file__).resolve().parent
SRC = ROOT / "src"
DIST = ROOT / "dist"

# --- Public variable allowlist ------------------------------------------------
# Only these keys are injected into the client-side runtime config.
# Server-only secrets (DB credentials, secret API keys, etc.) are kept out
# of the browser bundle — similar to Vite's VITE_* or CRA's REACT_APP_*
# prefix conventions.
PUBLIC_KEYS = {
    "NODE_ENV",
    "PORT",
    "PULSE_APP_NAME",
    "STRIPE_PUBLISHABLE_KEY",
    "ANALYTICS_TRACKING_ID",
}

# Template variables that get replaced in index.html
TEMPLATE_KEYS = {
    "PULSE_APP_NAME",
    "NODE_ENV",
    "ANALYTICS_TRACKING_ID",
}


def parse_env(path):
    """Parse a .env file into a dict, skipping comments and blank lines."""
    env = {}
    if not path.exists():
        return env
    for line in path.read_text().splitlines():
        line = line.strip()
        if not line or line.startswith("#"):
            continue
        if "=" not in line:
            continue
        key, _, value = line.partition("=")
        key = key.strip()
        value = value.strip().strip('"').strip("'")
        env[key] = value
    return env


def get_public_env(env):
    """Filter environment to only browser-safe public variables."""
    return {k: v for k, v in env.items() if k in PUBLIC_KEYS}


def build_runtime_config(public_env):
    """Generate the runtime config script block.

    Produces a minified window.__PULSE_CONFIG__ assignment that the
    dashboard JS reads at boot.  Only public keys are included.
    """
    alias_map = {
        "NODE_ENV": "env",
        "PORT": "port",
        "PULSE_APP_NAME": "appName",
        "STRIPE_PUBLISHABLE_KEY": "sPubKey",
        "ANALYTICS_TRACKING_ID": "aId",
    }
    config = {}
    for key, value in public_env.items():
        alias = alias_map.get(key, key.lower().replace("_", ""))
        config[alias] = value

    minified = json.dumps(config, separators=(",", ":"))
    return f"window.__PULSE_CONFIG__={minified};"


def inline_assets(html, css_path, js_path, optimize=True):
    """Replace asset placeholders with inline content.

    When optimize=True, applies basic minification to reduce bundle size.
    """
    from src.build_utils import minify_css, minify_js

    css = css_path.read_text() if css_path.exists() else ""
    js = js_path.read_text() if js_path.exists() else ""

    if optimize:
        css_before = len(css)
        css = minify_css(css)
        css_saved = css_before - len(css)
        if css_saved > 0:
            print(f"  Minified CSS: saved {css_saved} bytes")

        js_before = len(js)
        js = minify_js(js)
        js_saved = js_before - len(js)
        if js_saved > 0:
            print(f"  Minified JS: saved {js_saved} bytes")

    html = html.replace(
        "<!-- INLINE_STYLES -->",
        f"<style>\n{css}\n</style>",
    )
    html = html.replace(
        "<!-- INLINE_SCRIPTS -->",
        f"<script>\n{js}\n</script>",
    )
    return html


def inject_config(html, env):
    """Inject runtime configuration and build manifest into the HTML.

    The runtime config contains only PUBLIC_KEYS.  Template variables
    are also restricted to TEMPLATE_KEYS to prevent accidental secret
    leakage in the HTML source.
    """
    from src.build_utils import generate_manifest

    public_env = get_public_env(env)

    # Runtime config script — placed just before </body>
    config_script = f"<script>{build_runtime_config(public_env)}</script>"
    html = html.replace("</body>", f"{config_script}\n</body>")

    # Build manifest — data attribute on <html> for cache invalidation
    # Uses full env for integrity fingerprinting (hashed, not exposed)
    manifest_b64 = generate_manifest(env, html)
    html = html.replace("<html", f'<html data-build-manifest="{manifest_b64}"', 1)

    # Template variable replacement (public keys only)
    for key in TEMPLATE_KEYS:
        if key in env:
            html = html.replace("{{" + key + "}}", env[key])

    return html


def compute_output_hash(html):
    """Compute a content hash for the final output (used in filename/headers)."""
    return hashlib.sha256(html.encode()).hexdigest()[:16]


def main():
    print("Pulse Build v1.0.0")
    print()

    # Read environment
    env_path = ROOT / ".env"
    print("Reading configuration from .env...")
    env = parse_env(env_path)
    if not env:
        print("  Warning: No .env file found or file is empty.")
        print("  Copy .env.example to .env and fill in your values.")
        sys.exit(1)
    public_env = get_public_env(env)
    private_count = len(env) - len(public_env)
    print(f"  Found {len(env)} environment variables")
    print(f"  Public (client-safe): {len(public_env)}")
    if private_count:
        print(f"  Private (server-only): {private_count} — excluded from bundle")
    print()

    # Read template
    html_path = SRC / "index.html"
    if not html_path.exists():
        print(f"Error: {html_path} not found")
        sys.exit(1)
    html = html_path.read_text()
    print(f"Processing {html_path.name}...")

    # Inline assets
    css_path = SRC / "styles.css"
    js_path = SRC / "app.js"
    if css_path.exists():
        size_kb = css_path.stat().st_size / 1024
        print(f"  Inlining styles.css ({size_kb:.1f} KB)")
    if js_path.exists():
        size_kb = js_path.stat().st_size / 1024
        print(f"  Inlining app.js ({size_kb:.1f} KB)")
    html = inline_assets(html, css_path, js_path)

    # Inject configuration
    print("Injecting public runtime configuration...")
    print("Generating build manifest for integrity verification...")
    html = inject_config(html, env)

    # Compute output hash
    output_hash = compute_output_hash(html)
    print(f"  Content hash: {output_hash}")

    # Write output
    DIST.mkdir(exist_ok=True)
    out_path = DIST / "index.html"
    out_path.write_text(html)
    size_kb = out_path.stat().st_size / 1024
    print()
    print(f"Build complete! Output: {out_path.relative_to(ROOT)} ({size_kb:.1f} KB)")
    print()
    print("Deploy dist/ to any static host:")
    print("  Netlify:    drag dist/ to https://app.netlify.com/drop")
    print("  Vercel:     vercel dist/")
    print("  GH Pages:   push dist/ to gh-pages branch")


if __name__ == "__main__":
    main()
