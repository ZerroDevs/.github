#!/usr/bin/env python3
"""Generate dark and light animated telemetry SVGs for ZerroDevs organization."""

from __future__ import annotations

import datetime as dt
import json
import os
import urllib.request
import xml.etree.ElementTree as ET
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
ASSETS = ROOT / "assets"

THEMES = {
    "dark": {
        "filename": "org-telemetry.svg",
        "bg": "#0D1117",
        "border": "#21262D",
        "card_bg": "#141A24",
        "card_border": "#1E293B",
        "track": "#161B22",
        "divider": "#21262D",
        "title_left": "#58A6FF",
        "title_right": "#10B981",
        "text": "#E6EDF3",
        "muted": "#8B949E",
        "c1": "#2B88D8",
        "c2": "#10B981",
        "c3": "#8B5CF6",
        "a1": "#4FC3F7",
        "a2": "#34D399",
        "a3": "#C084FC",
        "amber": "#F59E0B",
        "green": "#22C55E",
        "shimmer": "#FFFFFF",
    },
    "light": {
        "filename": "org-telemetry-light.svg",
        "bg": "#F8FAFC",
        "border": "#CBD5E1",
        "card_bg": "#FFFFFF",
        "card_border": "#E2E8F0",
        "track": "#E2E8F0",
        "divider": "#CBD5E1",
        "title_left": "#0284C7",
        "title_right": "#059669",
        "text": "#0F172A",
        "muted": "#475569",
        "c1": "#0284C7",
        "c2": "#059669",
        "c3": "#7C3AED",
        "a1": "#0284C7",
        "a2": "#059669",
        "a3": "#7C3AED",
        "amber": "#D97706",
        "green": "#16A34A",
        "shimmer": "#FFFFFF",
    },
}


def gh_get(path: str) -> object:
    url = f"https://api.github.com/{path}"
    headers = {
        "Accept": "application/vnd.github+json",
        "User-Agent": "ZerroDevs-Org-Telemetry",
    }
    token = os.environ.get("GITHUB_TOKEN") or os.environ.get("GH_TOKEN")
    if token:
        headers["Authorization"] = f"Bearer {token}"
    req = urllib.request.Request(url, headers=headers)
    with urllib.request.urlopen(req, timeout=20) as resp:
        return json.loads(resp.read().decode("utf-8"))


def collect_org_metrics() -> dict[str, object]:
    repos = list(gh_get("orgs/ZerroDevs/repos?type=public&per_page=100"))
    repos = [r for r in repos if r.get("name") != ".github"]
    repo_count = len(repos)
    total_stars = sum(int(r.get("stargazers_count", 0)) for r in repos)
    stars_by_name = {r["name"]: int(r.get("stargazers_count", 0)) for r in repos}

    dl_by_name: dict[str, int] = {}
    cryotray_tag = "v0.0.113"
    for r in repos:
        name = r["name"]
        dl = 0
        try:
            rels = gh_get(f"repos/ZerroDevs/{name}/releases?per_page=30")
            for idx, rel in enumerate(rels):
                if idx == 0 and name == "CryoTray" and rel.get("tag_name"):
                    cryotray_tag = str(rel["tag_name"])
                for a in rel.get("assets", []):
                    dl += int(a.get("download_count", 0))
        except Exception:
            pass
        dl_by_name[name] = dl

    total_dl = sum(dl_by_name.values())
    ct_dl = dl_by_name.get("CryoTray", 0)
    cu_dl = dl_by_name.get("CryoUtils", 0)
    other_dl = max(0, total_dl - ct_dl - cu_dl)
    max_dl = max(total_dl, 1)

    return {
        "repo_count": repo_count,
        "total_stars": total_stars,
        "total_downloads": total_dl,
        "cryotray_dl": ct_dl,
        "cryoutils_dl": cu_dl,
        "other_dl": other_dl,
        "w_ct": max(24, int(385 * (ct_dl / max_dl))),
        "w_cu": max(24, int(385 * max(cu_dl, 15) / max_dl)),
        "w_ah": max(24, int(385 * min(1.0, stars_by_name.get("AgentsHub-Desktop", 10) / max(total_stars, 1) * 1.7))),
        "agentshub_stars": stars_by_name.get("AgentsHub-Desktop", 10),
        "cryotray_tag": cryotray_tag,
        "updated_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"),
    }


def render_svg(theme_name: str, t: dict[str, str], m: dict[str, object]) -> str:
    sfx = theme_name[0].upper()
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 880 218" width="880" height="218" role="img" aria-label="ZerroDevs Live Org Telemetry &amp; Adoption ({theme_name})">
  <defs>
    <linearGradient id="orgShim{sfx}" x1="0" y1="0" x2="1" y2="0">
      <stop offset="0%" stop-color="{t['shimmer']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['shimmer']}" stop-opacity="0.38"/>
      <stop offset="100%" stop-color="{t['shimmer']}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="oClip1{sfx}"><rect x="24" y="65" width="{m['w_ct']}" height="8" rx="4"/></clipPath>
    <clipPath id="oClip2{sfx}"><rect x="24" y="106" width="{m['w_cu']}" height="8" rx="4"/></clipPath>
    <clipPath id="oClip3{sfx}"><rect x="24" y="147" width="{m['w_ah']}" height="8" rx="4"/></clipPath>
  </defs>

  <rect x="1" y="1" width="878" height="216" rx="10" fill="{t['bg']}" stroke="{t['border']}" stroke-width="1"/>

  <text x="24" y="30" fill="{t['title_left']}" font-family="ui-sans-serif, Segoe UI, sans-serif" font-size="13.5" font-weight="700">
    Suite Adoption &amp; Community Reach
  </text>

  <!-- Bar 1: CryoTray Downloads -->
  <text x="24" y="57" fill="{t['text']}" font-family="ui-sans-serif, Segoe UI, sans-serif" font-size="11.5" font-weight="600">1. CryoTray Releases ({m['cryotray_tag']})</text>
  <text x="415" y="57" fill="{t['a1']}" font-family="ui-monospace, Consolas, monospace" font-size="11" font-weight="700" text-anchor="end">{m['cryotray_dl']} DLs</text>
  <rect x="24" y="65" width="391" height="8" rx="4" fill="{t['track']}"/>
  <rect x="24" y="65" width="{m['w_ct']}" height="8" rx="4" fill="{t['c1']}"/>
  <g clip-path="url(#oClip1{sfx})">
    <rect x="-70" y="65" width="70" height="8" fill="url(#orgShim{sfx})">
      <animate attributeName="x" from="-70" to="420" dur="3.1s" repeatCount="indefinite"/>
    </rect>
  </g>

  <!-- Bar 2: CryoUtils Downloads -->
  <text x="24" y="98" fill="{t['text']}" font-family="ui-sans-serif, Segoe UI, sans-serif" font-size="11.5" font-weight="600">2. CryoUtils Suite (3.4 MB Lite)</text>
  <text x="415" y="98" fill="{t['a2']}" font-family="ui-monospace, Consolas, monospace" font-size="11" font-weight="700" text-anchor="end">{m['cryoutils_dl']} DLs</text>
  <rect x="24" y="106" width="391" height="8" rx="4" fill="{t['track']}"/>
  <rect x="24" y="106" width="{m['w_cu']}" height="8" rx="4" fill="{t['c2']}"/>
  <g clip-path="url(#oClip2{sfx})">
    <rect x="-70" y="106" width="70" height="8" fill="url(#orgShim{sfx})">
      <animate attributeName="x" from="-70" to="420" dur="3.6s" repeatCount="indefinite"/>
    </rect>
  </g>

  <!-- Bar 3: AgentsHub Stars -->
  <text x="24" y="139" fill="{t['text']}" font-family="ui-sans-serif, Segoe UI, sans-serif" font-size="11.5" font-weight="600">3. AgentsHub-Desktop (AI Control Plane)</text>
  <text x="415" y="139" fill="{t['a3']}" font-family="ui-monospace, Consolas, monospace" font-size="11" font-weight="700" text-anchor="end">{m['agentshub_stars']} Stars</text>
  <rect x="24" y="147" width="391" height="8" rx="4" fill="{t['track']}"/>
  <rect x="24" y="147" width="{m['w_ah']}" height="8" rx="4" fill="{t['c3']}"/>
  <g clip-path="url(#oClip3{sfx})">
    <rect x="-70" y="147" width="70" height="8" fill="url(#orgShim{sfx})">
      <animate attributeName="x" from="-70" to="420" dur="4.1s" repeatCount="indefinite"/>
    </rect>
  </g>

  <text x="24" y="182" fill="{t['muted']}" font-family="ui-monospace, Consolas, monospace" font-size="10.5">
    + CryoFile &amp; CryoTweaks ({m['other_dl']} DLs) &#183; CryoNet Active Dev
  </text>
  <text x="24" y="201" fill="{t['muted']}" font-family="ui-monospace, Consolas, monospace" font-size="9.5">
    AUTO-SYNC &#183; {m['updated_utc']} UTC &#183; GITHUB.COM/ZERRODEVS
  </text>

  <line x1="448" y1="22" x2="448" y2="196" stroke="{t['divider']}" stroke-width="1"/>

  <text x="472" y="30" fill="{t['title_right']}" font-family="ui-sans-serif, Segoe UI, sans-serif" font-size="13.5" font-weight="700">
    Live Organization Telemetry &amp; Guarantees
  </text>

  <g transform="translate(472, 44)">
    <rect width="122" height="48" rx="6" fill="{t['card_bg']}" stroke="{t['card_border']}"/>
    <text x="12" y="18" fill="{t['muted']}" font-family="ui-monospace, Consolas, monospace" font-size="9.5" font-weight="700">SUITE APPS</text>
    <text x="12" y="39" fill="{t['a1']}" font-family="ui-monospace, Consolas, monospace" font-size="16" font-weight="700">{m['repo_count']}</text>
  </g>

  <g transform="translate(603, 44)">
    <rect width="122" height="48" rx="6" fill="{t['card_bg']}" stroke="{t['card_border']}"/>
    <text x="12" y="18" fill="{t['muted']}" font-family="ui-monospace, Consolas, monospace" font-size="9.5" font-weight="700">ORG STARS</text>
    <text x="12" y="39" fill="{t['amber']}" font-family="ui-monospace, Consolas, monospace" font-size="16" font-weight="700">{m['total_stars']}</text>
  </g>

  <g transform="translate(734, 44)">
    <rect width="122" height="48" rx="6" fill="{t['card_bg']}" stroke="{t['card_border']}"/>
    <text x="12" y="18" fill="{t['muted']}" font-family="ui-monospace, Consolas, monospace" font-size="9.5" font-weight="700">DOWNLOADS</text>
    <circle cx="108" cy="14" r="3" fill="{t['green']}">
      <animate attributeName="opacity" values="1;0.3;1" dur="1.8s" repeatCount="indefinite"/>
    </circle>
    <text x="12" y="39" fill="{t['green']}" font-family="ui-monospace, Consolas, monospace" font-size="16" font-weight="700">{m['total_downloads']}+</text>
  </g>

  <g transform="translate(472, 102)">
    <rect width="186" height="46" rx="6" fill="{t['card_bg']}" stroke="{t['card_border']}"/>
    <text x="12" y="19" fill="{t['a1']}" font-family="ui-monospace, Consolas, monospace" font-size="11.5" font-weight="700">Zero Telemetry</text>
    <text x="12" y="36" fill="{t['muted']}" font-family="ui-sans-serif, Segoe UI, sans-serif" font-size="10">100% local &amp; offline-first</text>
  </g>

  <g transform="translate(670, 102)">
    <rect width="186" height="46" rx="6" fill="{t['card_bg']}" stroke="{t['card_border']}"/>
    <text x="12" y="19" fill="{t['green']}" font-family="ui-monospace, Consolas, monospace" font-size="11.5" font-weight="700">SHA-256 Verified</text>
    <text x="12" y="36" fill="{t['muted']}" font-family="ui-sans-serif, Segoe UI, sans-serif" font-size="10">Signed Inno Setup + Rollback</text>
  </g>

  <g transform="translate(472, 156)">
    <rect width="186" height="46" rx="6" fill="{t['card_bg']}" stroke="{t['card_border']}"/>
    <text x="12" y="19" fill="{t['amber']}" font-family="ui-monospace, Consolas, monospace" font-size="11.5" font-weight="700">Full &amp; ~3.4 MB Lite</text>
    <text x="12" y="36" fill="{t['muted']}" font-family="ui-sans-serif, Segoe UI, sans-serif" font-size="10">Native .NET 10 WPF speed</text>
  </g>

  <g transform="translate(670, 156)">
    <rect width="186" height="46" rx="6" fill="{t['card_bg']}" stroke="{t['card_border']}"/>
    <text x="12" y="19" fill="{t['a3']}" font-family="ui-monospace, Consolas, monospace" font-size="11.5" font-weight="700">EN / AR (RTL)</text>
    <text x="12" y="36" fill="{t['muted']}" font-family="ui-sans-serif, Segoe UI, sans-serif" font-size="10">Mirrored bilingual parity</text>
  </g>
</svg>
"""


def main() -> None:
    metrics = collect_org_metrics()
    ASSETS.mkdir(parents=True, exist_ok=True)
    for theme_name, theme in THEMES.items():
        svg = render_svg(theme_name, theme, metrics)
        ET.fromstring(svg)
        out_path = ASSETS / theme["filename"]
        out_path.write_text(svg, encoding="utf-8", newline="\n")
        print(f"Wrote {out_path.name}: {metrics}")


if __name__ == "__main__":
    main()
