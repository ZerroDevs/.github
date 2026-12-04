#!/usr/bin/env python3
"""Generate dark and light telemetry SVGs for ZerroDevs organization."""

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
        "bg": "#0B0F14",
        "border": "#222A35",
        "card_bg": "#11161D",
        "card_border": "#222A35",
        "track": "#18202B",
        "divider": "#222A35",
        "section": "#8A96A8",
        "text": "#F0F4F8",
        "muted": "#7D899B",
        "subtle": "#5C6777",
        "accent": "#38BDF8",
        "bar1": "#38BDF8",
        "bar2": "#34D399",
        "bar3": "#A78BFA",
        "amber": "#F59E0B",
        "green": "#34D399",
    },
    "light": {
        "filename": "org-telemetry-light.svg",
        "bg": "#FFFFFF",
        "border": "#D8DEE6",
        "card_bg": "#F6F8FA",
        "card_border": "#D8DEE6",
        "track": "#E5EAF0",
        "divider": "#D8DEE6",
        "section": "#525E6F",
        "text": "#111827",
        "muted": "#525E6F",
        "subtle": "#7A8699",
        "accent": "#0284C7",
        "bar1": "#0284C7",
        "bar2": "#059669",
        "bar3": "#7C3AED",
        "amber": "#D97706",
        "green": "#059669",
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
    latest_tags: dict[str, str] = {}
    for r in repos:
        name = r["name"]
        dl = 0
        try:
            rels = gh_get(f"repos/ZerroDevs/{name}/releases?per_page=30")
            for idx, rel in enumerate(rels):
                if idx == 0 and rel.get("tag_name"):
                    latest_tags[name] = str(rel["tag_name"])
                for a in rel.get("assets", []):
                    dl += int(a.get("download_count", 0))
        except Exception:
            pass
        dl_by_name[name] = dl

    total_dl = sum(dl_by_name.values())
    ct_dl = dl_by_name.get("CryoTray", 0)
    cu_dl = dl_by_name.get("CryoUtils", 0)
    cn_dl = dl_by_name.get("CryoNet", 0)
    other_dl = max(0, total_dl - ct_dl - cu_dl)
    max_dl = max(total_dl, 1)
    bar_max = 486

    return {
        "repo_count": repo_count,
        "total_stars": total_stars,
        "total_downloads": total_dl,
        "cryotray_dl": ct_dl,
        "cryoutils_dl": cu_dl,
        "cryonet_dl": cn_dl,
        "other_dl": other_dl,
        "w_ct": max(28, int(bar_max * (ct_dl / max_dl))),
        "w_cu": max(28, int(bar_max * max(cu_dl, 15) / max_dl)),
        "w_ah": max(28, int(bar_max * min(1.0, stars_by_name.get("AgentsHub-Desktop", 10) / max(total_stars, 1) * 1.7))),
        "agentshub_stars": stars_by_name.get("AgentsHub-Desktop", 10),
        "cryotray_tag": latest_tags.get("CryoTray", "v0.0.113"),
        "cryonet_tag": latest_tags.get("CryoNet", "v0.0.101"),
        "updated_utc": dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d"),
    }


def render_svg(theme_name: str, t: dict[str, str], m: dict[str, object]) -> str:
    sfx = theme_name[0].upper()
    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 1120 236" width="1120" height="236" role="img" aria-label="ZerroDevs Organization Metrics ({theme_name})">
  <defs>
    <linearGradient id="divPulse{sfx}" x1="0" y1="0" x2="0" y2="1">
      <stop offset="0%" stop-color="{t['accent']}" stop-opacity="0"/>
      <stop offset="50%" stop-color="{t['accent']}" stop-opacity="0.8"/>
      <stop offset="100%" stop-color="{t['accent']}" stop-opacity="0"/>
    </linearGradient>
    <clipPath id="divClip{sfx}"><rect x="559" y="24" width="2" height="188"/></clipPath>
  </defs>

  <rect x="0.5" y="0.5" width="1119" height="235" rx="10" fill="{t['bg']}" stroke="{t['border']}"/>

  <!-- Left Column: Suite Distribution -->
  <text x="28" y="34" fill="{t['section']}" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11" font-weight="700" letter-spacing="0.8">SUITE DISTRIBUTION &amp; RELEASES</text>

  <!-- Bar 1: CryoTray -->
  <text x="28" y="66" fill="{t['text']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="13" font-weight="600">CryoTray ({m['cryotray_tag']})</text>
  <text x="514" y="66" fill="{t['bar1']}" font-family="ui-monospace, Consolas, monospace" font-size="12" font-weight="600" text-anchor="end">{m['cryotray_dl']} DLs</text>
  <rect x="28" y="75" width="486" height="6" rx="3" fill="{t['track']}"/>
  <rect x="28" y="75" width="{m['w_ct']}" height="6" rx="3" fill="{t['bar1']}">
    <animate attributeName="width" from="0" to="{m['w_ct']}" dur="1.0s" calcMode="spline" keySplines="0.16 1 0.3 1" fill="freeze"/>
  </rect>

  <!-- Bar 2: CryoUtils -->
  <text x="28" y="110" fill="{t['text']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="13" font-weight="600">CryoUtils (3.4 MB Lite)</text>
  <text x="514" y="110" fill="{t['bar2']}" font-family="ui-monospace, Consolas, monospace" font-size="12" font-weight="600" text-anchor="end">{m['cryoutils_dl']} DLs</text>
  <rect x="28" y="119" width="486" height="6" rx="3" fill="{t['track']}"/>
  <rect x="28" y="119" width="{m['w_cu']}" height="6" rx="3" fill="{t['bar2']}">
    <animate attributeName="width" from="0" to="{m['w_cu']}" dur="1.15s" calcMode="spline" keySplines="0.16 1 0.3 1" fill="freeze"/>
  </rect>

  <!-- Bar 3: AgentsHub-Desktop -->
  <text x="28" y="154" fill="{t['text']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="13" font-weight="600">AgentsHub-Desktop</text>
  <text x="514" y="154" fill="{t['bar3']}" font-family="ui-monospace, Consolas, monospace" font-size="12" font-weight="600" text-anchor="end">{m['agentshub_stars']} Stars</text>
  <rect x="28" y="163" width="486" height="6" rx="3" fill="{t['track']}"/>
  <rect x="28" y="163" width="{m['w_ah']}" height="6" rx="3" fill="{t['bar3']}">
    <animate attributeName="width" from="0" to="{m['w_ah']}" dur="1.3s" calcMode="spline" keySplines="0.16 1 0.3 1" fill="freeze"/>
  </rect>

  <text x="28" y="196" fill="{t['muted']}" font-family="ui-monospace, Consolas, monospace" font-size="11">CryoNet {m['cryonet_tag']}  ·  CryoFile &amp; CryoTweaks ({m['other_dl']} DLs)</text>
  <text x="28" y="216" fill="{t['subtle']}" font-family="ui-monospace, Consolas, monospace" font-size="10">AUTO-SYNC · {m['updated_utc']} UTC · GITHUB.COM/ZERRODEVS</text>

  <!-- Center Hairline Divider with subtle pulse -->
  <line x1="560" y1="24" x2="560" y2="212" stroke="{t['divider']}" stroke-width="1"/>
  <g clip-path="url(#divClip{sfx})">
    <rect x="559.25" y="-40" width="1.5" height="64" fill="url(#divPulse{sfx})">
      <animate attributeName="y" from="-40" to="220" dur="5.5s" repeatCount="indefinite"/>
    </rect>
  </g>

  <!-- Right Column: Organization Snapshot -->
  <text x="588" y="34" fill="{t['section']}" font-family="ui-monospace, SFMono-Regular, Menlo, Consolas, monospace" font-size="11" font-weight="700" letter-spacing="0.8">ORGANIZATION SNAPSHOT</text>

  <!-- 3 KPI Tiles -->
  <g transform="translate(588, 48)">
    <rect width="160" height="54" rx="8" fill="{t['card_bg']}" stroke="{t['card_border']}"/>
    <text x="14" y="20" fill="{t['muted']}" font-family="ui-monospace, Consolas, monospace" font-size="10" font-weight="600">SUITE APPS</text>
    <text x="14" y="43" fill="{t['text']}" font-family="ui-monospace, Consolas, monospace" font-size="18" font-weight="700">{m['repo_count']}</text>
  </g>

  <g transform="translate(760, 48)">
    <rect width="160" height="54" rx="8" fill="{t['card_bg']}" stroke="{t['card_border']}"/>
    <text x="14" y="20" fill="{t['muted']}" font-family="ui-monospace, Consolas, monospace" font-size="10" font-weight="600">ORG STARS</text>
    <text x="14" y="43" fill="{t['amber']}" font-family="ui-monospace, Consolas, monospace" font-size="18" font-weight="700">{m['total_stars']}</text>
  </g>

  <g transform="translate(932, 48)">
    <rect width="160" height="54" rx="8" fill="{t['card_bg']}" stroke="{t['card_border']}"/>
    <text x="14" y="20" fill="{t['muted']}" font-family="ui-monospace, Consolas, monospace" font-size="10" font-weight="600">RELEASE DLs</text>
    <circle cx="144" cy="16" r="3" fill="{t['green']}">
      <animate attributeName="opacity" values="1;0.3;1" dur="2.4s" repeatCount="indefinite"/>
    </circle>
    <text x="14" y="43" fill="{t['green']}" font-family="ui-monospace, Consolas, monospace" font-size="18" font-weight="700">{m['total_downloads']}+</text>
  </g>

  <!-- 4 Engineering Standard Tiles -->
  <g transform="translate(588, 114)">
    <rect width="246" height="46" rx="8" fill="{t['card_bg']}" stroke="{t['card_border']}"/>
    <text x="14" y="20" fill="{t['text']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="12.5" font-weight="600">Zero Telemetry</text>
    <text x="14" y="37" fill="{t['muted']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="10.5">100% local &amp; offline-first</text>
  </g>

  <g transform="translate(846, 114)">
    <rect width="246" height="46" rx="8" fill="{t['card_bg']}" stroke="{t['card_border']}"/>
    <text x="14" y="20" fill="{t['text']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="12.5" font-weight="600">SHA-256 Verified</text>
    <text x="14" y="37" fill="{t['muted']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="10.5">Inno Setup installers + rollback</text>
  </g>

  <g transform="translate(588, 170)">
    <rect width="246" height="46" rx="8" fill="{t['card_bg']}" stroke="{t['card_border']}"/>
    <text x="14" y="20" fill="{t['text']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="12.5" font-weight="600">Full &amp; ~3.4 MB Lite</text>
    <text x="14" y="37" fill="{t['muted']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="10.5">Native .NET 10 WPF speed</text>
  </g>

  <g transform="translate(846, 170)">
    <rect width="246" height="46" rx="8" fill="{t['card_bg']}" stroke="{t['card_border']}"/>
    <text x="14" y="20" fill="{t['text']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="12.5" font-weight="600">EN / AR (RTL)</text>
    <text x="14" y="37" fill="{t['muted']}" font-family="-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, sans-serif" font-size="10.5">Mirrored bilingual parity</text>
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
