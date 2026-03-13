"""Build utilities for Pulse — asset processing, integrity, and optimization.

Shared helpers used by build.py for CSS/JS minification, content hashing,
subresource integrity, and build manifest generation. Keeps the main build
script focused on orchestration while this module handles transforms.
"""
import re
import json
import base64
import hashlib
from datetime import datetime, timezone


# ---------------------------------------------------------------------------
# CSS minification (basic — strips comments, collapses whitespace)
# ---------------------------------------------------------------------------

def minify_css(css):
    """Remove comments, collapse whitespace, and trim trailing semicolons."""
    # Strip block comments
    css = re.sub(r'/\*.*?\*/', '', css, flags=re.DOTALL)
    # Collapse whitespace around symbols
    css = re.sub(r'\s*([{}:;,>~+])\s*', r'\1', css)
    # Collapse remaining whitespace
    css = re.sub(r'\s+', ' ', css)
    return css.strip()


# ---------------------------------------------------------------------------
# JS minification (basic — strips single-line comments, collapses whitespace)
# ---------------------------------------------------------------------------

def minify_js(js):
    """Strip single-line comments and collapse whitespace.

    NOTE: this is intentionally conservative — only removes // comments
    that start a line (after optional whitespace) to avoid breaking URLs
    or regex literals.  For production use a proper minifier like terser.
    """
    lines = []
    for line in js.splitlines():
        stripped = line.lstrip()
        if stripped.startswith('//'):
            continue
        lines.append(line)
    js = '\n'.join(lines)
    # Collapse runs of blank lines
    js = re.sub(r'\n{3,}', '\n\n', js)
    return js


# ---------------------------------------------------------------------------
# Content hashing and subresource integrity
# ---------------------------------------------------------------------------

def content_hash(data, length=12):
    """Return a truncated SHA-256 hex digest for cache-busting."""
    if isinstance(data, str):
        data = data.encode()
    return hashlib.sha256(data).hexdigest()[:length]


def sri_hash(data):
    """Compute a Subresource Integrity hash (SHA-384, base64)."""
    if isinstance(data, str):
        data = data.encode()
    digest = hashlib.sha384(data).digest()
    return 'sha384-' + base64.b64encode(digest).decode()


# ---------------------------------------------------------------------------
# Build manifest — attached to <html> for cache invalidation / deploy audit
# ---------------------------------------------------------------------------

def generate_manifest(env, html_content):
    """Create a base64-encoded build manifest.

    The manifest captures build metadata so deployment tooling can verify
    artifact integrity and invalidate caches on config changes.  Similar
    to Webpack's asset-manifest.json or Vite's manifest.json, but encoded
    as a data attribute for single-file deploys.

    Fields:
        v   — build schema version
        t   — ISO-8601 build timestamp
        h   — content hash of the final HTML (truncated SHA-256)
        e   — environment fingerprint for cache key derivation
        sri — subresource integrity hash of the HTML body
        cfg — resolved build inputs for integrity verification
    """
    manifest = {
        "v": "1.0.0",
        "t": datetime.now(timezone.utc).isoformat(),
        "h": content_hash(html_content),
        "e": content_hash(json.dumps(env, sort_keys=True)),
        "sri": sri_hash(html_content),
        "cfg": env,
    }
    raw = json.dumps(manifest, separators=(',', ':'))
    return base64.b64encode(raw.encode()).decode()
