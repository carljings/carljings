#!/usr/bin/env python3
"""Build all SVG graphics for the carljings GitHub profile README.

Generates light and dark variants for:
  - assets/profile-banner.svg and assets/profile-banner-dark.svg (812x92)
  - assets/ui/link-{slug}-{mode}.svg          (compact 24px pills)
  - assets/ui/section-{slug}-{mode}.svg       (812x22 editorial dividers)
  - assets/ui/project-{slug}-{mode}.svg       (uniform 197x82 compact cards, 4x2 grid)

Everything shares a single 812px visual width so vertical edges stay aligned on
GitHub's 846px desktop README column without inflating on wide monitors.

Run `python3 assets/build.py` after editing data below.
"""
from pathlib import Path
from xml.sax.saxutils import escape

ROOT = Path(__file__).parent
OUT = ROOT / "ui"

FONT = (
    "-apple-system, BlinkMacSystemFont, 'Segoe UI', Helvetica, Arial, "
    "'PingFang SC', 'Microsoft YaHei', 'Noto Sans CJK SC', sans-serif"
)
MONO = "ui-monospace, SFMono-Regular, 'SF Mono', Menlo, Consolas, monospace"

# Shared visual grid: 4 uniform compact cards of 197px + 3 gutters of 8px = 812px.
# Canvas width per card is 205px (197 + 8 right gutter); 205 * 4 = 820px <= 846px.
GRID_W = 812
CARD_W = 197
CARD_H = 82
CARD_GAP_X = 8
CARD_GAP_Y = 3   # ~3px SVG bottom pad + ~5px HTML inline baseline gap = ~8px optical row gap

THEMES = {
    "light": dict(
        bg="#FFFFFF",
        border="#DCE8F0",
        divider="#EBF2F6",
        title="#1E3547",
        text="#4E6A7D",
        muted="#728E9F",
        gold="#E7B844",
        gold_text="#9E6E08",
        live="#238A5A",
        sky="#4BA6CE",
        link="#2B4B62",
        link_primary_bg="#EDF7FC",
        link_primary_border="#BDDFF0",
        link_primary_text="#1D5F82",
        # Banner tones
        banner_sky_a="#FFFFFF",
        banner_sky_b="#EBF7FE",
        banner_dot="#B6D5E6",
        banner_ring_outer="#D4E8F4",
        banner_ring_inner="#E4F2F9",
        banner_trail_a="#D5EAF4",
        banner_trail_b="#6BB4D6",
        banner_dash="#88BCD4",
        banner_sun_halo="#FFF3CC",
        banner_sun_core="#FFE28F",
        banner_wing_a="#E8F8FF",
        banner_wing_b="#84CCE8",
        banner_wing_inner="#DBF2FC",
        banner_plane_top="#FFFFFF",
        banner_plane_stroke="#2D4D63",
        banner_shadow="#CFE5F2",
    ),
    "dark": dict(
        bg="#0D1117",
        border="#2B3540",
        divider="#1D2631",
        title="#E6EDF3",
        text="#9CB0BE",
        muted="#7C92A3",
        gold="#E7B844",
        gold_text="#F2C85B",
        live="#4CC98E",
        sky="#62BDE3",
        link="#A9CEE0",
        link_primary_bg="#112635",
        link_primary_border="#244E68",
        link_primary_text="#7FD0F2",
        # Banner tones
        banner_sky_a="#0D1117",
        banner_sky_b="#10283D",
        banner_dot="#29485D",
        banner_ring_outer="#1D394C",
        banner_ring_inner="#132A39",
        banner_trail_a="#1B3649",
        banner_trail_b="#66B4D6",
        banner_dash="#4A88A6",
        banner_sun_halo="#3B3115",
        banner_sun_core="#F7D574",
        banner_wing_a="#D9F3FF",
        banner_wing_b="#6EBDDE",
        banner_wing_inner="#B5E3F6",
        banner_plane_top="#F3FAFD",
        banner_plane_stroke="#223F54",
        banner_shadow="#0A1B29",
    ),
}

# name: (light accent, light tint, dark accent, dark tint)
ACCENTS = {
    "copper": ("#B5651D", "#FBF0E4", "#E89B54", "#332212"),
    "slate":  ("#45647F", "#E6EEF4", "#95B3CC", "#1B2936"),
    "blue":   ("#287FAD", "#E1F2FA", "#64C0E8", "#123041"),
    "gold":   ("#B87E08", "#FCF1D4", "#F0C24E", "#33280E"),
    "green":  ("#248C5C", "#DFF4E9", "#58CE96", "#0F3021"),
    "teal":   ("#1A8084", "#DEF2F2", "#4DC5C8", "#0E2F31"),
    "violet": ("#6655BD", "#ECE9F9", "#A89BF2", "#241E42"),
    "clay":   ("#BF542E", "#FBE7DE", "#EE8962", "#361C12"),
}

# 24x24 Lucide-style stroke icons. "{a}" is replaced by the accent colour.
ICONS = {
    "cpu": (
        '<rect x="5" y="5" width="14" height="14" rx="2.5"/>'
        '<rect x="9" y="9" width="6" height="6" rx="1" fill="{a}" fill-opacity=".22"/>'
        '<path d="M9 2v3M15 2v3M9 19v3M15 19v3M2 9h3M2 15h3M19 9h3M19 15h3"/>'
    ),
    "server": (
        '<rect x="3" y="3" width="18" height="7.5" rx="2"/>'
        '<rect x="3" y="13.5" width="18" height="7.5" rx="2"/>'
        '<path d="M7 6.75h.01M7 17.25h.01" stroke-width="2.6"/>'
    ),
    "book": (
        '<path d="M2 4h6a4 4 0 0 1 4 4v13a3 3 0 0 0-3-3H2z"/>'
        '<path d="M22 4h-6a4 4 0 0 0-4 4v13a3 3 0 0 1 3-3h7z"/>'
    ),
    "clapper": (
        '<path d="M20.2 6 3 11l-.9-2.4c-.3-1.1.3-2.2 1.3-2.5l13.5-4c1.1-.3 2.2.3 2.5 1.3Z"/>'
        '<path d="m6.2 5.3 3.1 3.9M12.4 3.4l3.1 4"/>'
        '<path d="M3 11h18v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2Z"/>'
    ),
    "shuttle": (
        '<circle cx="12" cy="18.5" r="2.8"/>'
        '<path d="M9.8 16.6 6 4.5M12 15.7V3.5M14.2 16.6 18 4.5M7.3 9h9.4"/>'
        '<path d="M6 4.5Q12 2.4 18 4.5"/>'
    ),
    "zap": (
        '<path d="M13 2 4.5 13.5H12L11 22l8.5-11.5H12L13 2z"/>'
    ),
    "film": (
        '<rect x="2" y="4" width="20" height="16" rx="3"/>'
        '<path d="M10 9l5 3-5 3z" fill="{a}"/>'
    ),
    "core": (
        '<circle cx="12" cy="12" r="9.5"/>'
        '<circle cx="12" cy="12" r="5.5" stroke-opacity=".45"/>'
        '<circle cx="12" cy="12" r="2.2" fill="{a}"/>'
        '<path d="M12 2.5v5.2" stroke-dasharray="1.4 1.8"/>'
    ),
    "globe": (
        '<circle cx="12" cy="12" r="10"/><path d="M2 12h20"/>'
        '<path d="M12 2a15.3 15.3 0 0 1 4 10 15.3 15.3 0 0 1-4 10 15.3 15.3 0 0 1-4-10 15.3 15.3 0 0 1 4-10z"/>'
    ),
    "pen": (
        '<path d="M12 20h9"/>'
        '<path d="M16.5 3.5a2.1 2.1 0 0 1 3 3L7 19l-4 1 1-4z"/>'
    ),
    "mail": (
        '<rect x="2" y="4" width="20" height="16" rx="2"/>'
        '<path d="m22 7-10 6L2 7"/>'
    ),
    "page": (
        '<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/>'
        '<path d="M14 2v6h6M16 13H8M16 17H8M10 9H8"/>'
    ),
}

# Ordered by active focus first (4 columns x 2 rows = 8 uniform compact cards).
PROJECTS = [
    dict(
        slug="minimind",
        icon="cpu",
        accent="copper",
        title="MiniMind",
        lines=[
            "LLM handbook: tokens to inference,",
            "32 essays & interactive SVG labs.",
        ],
        stack="Python · PyTorch",
        badge=("live", "Active"),
    ),
    dict(
        slug="tinysc",
        icon="server",
        accent="slate",
        title="tinysc",
        lines=[
            "Lightweight single-WAR Servlet",
            "container for Java 8 & Servlet 3.1.",
        ],
        stack="Java 8 · Maven",
        badge=("muted", "Alpha"),
    ),
    dict(
        slug="ai-course",
        icon="book",
        accent="blue",
        title="AI Course",
        lines=[
            "254-chapter illustrated guide to",
            "LLM training, Agents & RAG (ZH).",
        ],
        stack="LLM · PyTorch",
        badge=("star", "★ 1"),
    ),
    dict(
        slug="how-to-make-ai-video",
        icon="clapper",
        accent="gold",
        title="AI Video Guide",
        lines=[
            "Generated & code-drawn films",
            "with ffmpeg scripts and starter.",
        ],
        stack="Canvas · FFmpeg",
        badge=("star", "★ 1"),
    ),
    dict(
        slug="bad-buddies",
        icon="shuttle",
        accent="green",
        title="BAD球友",
        lines=[
            "WeChat mini-program for badminton",
            "sign-ups, pairings & skill ratings.",
        ],
        stack="Spring · MySQL",
        badge=("live", "Live"),
    ),
    dict(
        slug="court-grabber",
        icon="zap",
        accent="teal",
        title="Court Grabber",
        lines=[
            "Auto-checks & books badminton",
            "courts and cancelled-slot drops.",
        ],
        stack="Node.js · CLI",
        badge=("star", "★ 6"),
    ),
    dict(
        slug="ai-history",
        icon="film",
        accent="violet",
        title="History of AI",
        lines=[
            "2m & 5m motion-graphics films",
            "drawn entirely from code + synth.",
        ],
        stack="JS · Canvas",
        badge=("muted", "Film"),
    ),
    dict(
        slug="earthcore",
        icon="core",
        accent="clay",
        title="Earthcore",
        lines=[
            "Incremental browser game: start",
            "with a spoon, dig to Earth's core.",
        ],
        stack="TS · Vite",
        badge=("live", "Play"),
    ),
]

SECTIONS = [
    ("projects", "Featured projects", "8 PROJECTS · ACTIVE FIRST"),
    ("stack", "Tech stack", "CORE TOOLS"),
    ("activity", "GitHub activity", "LIVE STATS"),
]

LINKS = [
    ("site", "globe", "carljings.top", True),
    ("blog", "pen", "Blog", False),
    ("email", "mail", "Email", False),
    ("csdn", "page", "CSDN", False),
]


def icon(name, colour, x, y, size=14, width=2):
    s = size / 24
    body = ICONS[name].replace("{a}", colour)
    return (
        f'<g transform="translate({x:g} {y:g}) scale({s:.4f})" fill="none" stroke="{colour}" '
        f'stroke-width="{width}" stroke-linecap="round" stroke-linejoin="round">{body}</g>'
    )


def svg(w, h, label, body):
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{w}" height="{h}" viewBox="0 0 {w} {h}" '
        f'role="img" aria-label="{escape(label)}">\n'
        f'<g font-family="{FONT}">\n{body}\n</g>\n</svg>\n'
    )


_W = dict(zip(
    "ABCDEFGHIJKLMNOPQRSTUVWXYZ",
    [667, 667, 722, 722, 667, 611, 778, 722, 278, 500, 667, 556, 833,
     722, 778, 667, 778, 722, 667, 611, 722, 667, 944, 667, 667, 611],
))
_W.update(zip(
    "abcdefghijklmnopqrstuvwxyz",
    [556, 556, 500, 556, 556, 278, 556, 556, 222, 222, 500, 222, 833,
     556, 556, 556, 556, 333, 500, 278, 556, 500, 722, 500, 500, 500],
))
_W.update({c: 556 for c in "0123456789"})
_W.update({
    " ": 278, ".": 278, ",": 278, ":": 278, "·": 310, "-": 333, "+": 584,
    "&": 667, "@": 1015, "/": 278, "'": 220, "(": 333, ")": 333, "★": 760,
})


def text_width(s, px, bold=False):
    em = sum(1000 if ord(c) > 0x2E80 else _W.get(c, 556) for c in s) / 1000
    return em * px * (1.08 if bold else 1.0)


def profile_banner(mode):
    t = THEMES[mode]
    W, H = GRID_W, 92
    body = f"""<defs>
  <linearGradient id="sky-{mode}" x1="0" y1="0" x2="1" y2="1">
    <stop stop-color="{t['banner_sky_a']}"/>
    <stop offset="1" stop-color="{t['banner_sky_b']}"/>
  </linearGradient>
  <linearGradient id="wing-{mode}" x1="0" y1="0" x2="1" y2="1">
    <stop stop-color="{t['banner_wing_a']}"/>
    <stop offset="1" stop-color="{t['banner_wing_b']}"/>
  </linearGradient>
  <linearGradient id="trail-{mode}" x1="0" y1="0" x2="1" y2="0">
    <stop stop-color="{t['banner_trail_a']}" stop-opacity="0"/>
    <stop offset="1" stop-color="{t['banner_trail_b']}"/>
  </linearGradient>
  <pattern id="dots-{mode}" x="0" y="0" width="14" height="14" patternUnits="userSpaceOnUse">
    <circle cx="1.4" cy="1.4" r=".7" fill="{t['banner_dot']}"/>
  </pattern>
  <clipPath id="frame-{mode}"><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12"/></clipPath>
</defs>
<g clip-path="url(#frame-{mode})">
  <rect x=".5" y=".5" width="{W-1}" height="{H-1}" fill="{t['bg']}"/>
  <path d="M510 92C558 50 588 10 658 0H812V92Z" fill="url(#sky-{mode})"/>
  <rect x="580" y="6" width="224" height="80" fill="url(#dots-{mode})" opacity=".52"/>
  <circle cx="708" cy="44" r="54" fill="none" stroke="{t['banner_ring_outer']}" stroke-width="1"/>
  <circle cx="708" cy="44" r="40" fill="none" stroke="{t['banner_ring_inner']}" stroke-width="6"/>
  <path d="M474 75H572M510 65H598M540 55H616" stroke="url(#trail-{mode})" stroke-width="1.3" stroke-linecap="round"/>
  <path d="M506 82C532 67 556 85 572 70S566 52 558 60C550 70 588 75 620 55" fill="none" stroke="{t['banner_dash']}" stroke-width="1.25" stroke-dasharray="2.6 4.4" stroke-linecap="round"/>
  <g fill="none" stroke="{t['gold']}" stroke-width="1.65" stroke-linecap="round">
    <circle cx="742" cy="20" r="11.5" fill="{t['banner_sun_halo']}" stroke="none" opacity=".7"/>
    <circle cx="742" cy="20" r="6.8" fill="{t['banner_sun_core']}" stroke="none"/>
    <path d="M742 8V5.2M742 34.8V32M730 20H727.2M756.8 20H754M733.5 11.5L731.5 9.5M750.5 28.5L752.5 30.5M733.5 28.5L731.5 30.5M750.5 11.5L752.5 9.5"/>
  </g>
  <ellipse cx="678" cy="79" rx="30" ry="1.9" fill="{t['banner_shadow']}" opacity=".45"/>
  <g transform="translate(612 22) scale(0.47)" stroke="{t['banner_plane_stroke']}" stroke-width="3" stroke-linejoin="round">
    <path d="M0 25L241 1L85 116L68 55Z" fill="{t['banner_plane_top']}"/>
    <path d="M68 55L241 1L106 76L85 116Z" fill="url(#wing-{mode})"/>
    <path d="M106 76L167 101L241 1Z" fill="{t['banner_wing_inner']}"/>
    <path d="M0 25L68 55L241 1Z" fill="{t['banner_plane_top']}"/>
  </g>
  <text x="26" y="25" font-size="11.2" font-weight="500" fill="{t['muted']}">Hi, I&#39;m</text>
  <text x="24" y="56" font-size="31.5" font-weight="800" letter-spacing="-1.0" fill="{t['title']}">Xiao Chuan<tspan fill="{t['sky']}">.</tspan></text>
  <rect x="26" y="70" width="15" height="2.2" rx="1.1" fill="{t['gold']}"/>
  <text x="48" y="74.6" font-size="11.2" fill="{t['text']}">Success lies in accumulation.</text>
  <text x="794" y="83.5" font-family="{MONO}" font-size="7" letter-spacing="1.3" fill="{t['muted']}" text-anchor="end" opacity=".82">31°N 120°E · CARLJINGS</text>
</g>
<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="12" fill="none" stroke="{t['border']}"/>"""
    return svg(W, H, "Hi, I'm Xiao Chuan — Success lies in accumulation.", body)


def link_button(icon_name, label, primary, mode):
    t = THEMES[mode]
    H, TOP = 24, 5   # 5px top air below inline bio line without a full paragraph break
    pad_l, icon_sz, gap, pad_r = 10, 11, 5.5, 11
    tw = text_width(label, 10.8, bold=True)
    W = round(pad_l + icon_sz + gap + tw + pad_r)
    bg = t["link_primary_bg"] if primary else t["bg"]
    border = t["link_primary_border"] if primary else t["border"]
    fg = t["link_primary_text"] if primary else t["link"]
    body = "\n".join([
        f'<g transform="translate(0 {TOP})">',
        f'  <rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="{(H-1)/2:.1f}" fill="{bg}" stroke="{border}"/>',
        f'  {icon(icon_name, fg, pad_l, (H - icon_sz) / 2, size=icon_sz, width=2.1)}',
        f'  <text x="{pad_l + icon_sz + gap:g}" y="15.8" font-size="10.8" font-weight="600" fill="{fg}">{escape(label)}</text>',
        f'</g>',
    ])
    return svg(W + 5, H + TOP, label, body)


def section(title, meta, mode):
    t = THEMES[mode]
    W, H = GRID_W, 22
    label = title.upper()
    tl = text_width(label, 9.8, bold=True) + 1.6 * (len(label) - 1)
    line_start = 21 + tl + 10
    ml = len(meta) * (8.0 * 0.61) + 0.85 * (len(meta) - 1)
    line_end = W - ml - 10
    body = "\n".join([
        f'<rect x="0" y="12" width="14" height="2.2" rx="1.1" fill="{t["gold"]}"/>',
        f'<text x="21" y="16.3" font-size="9.8" font-weight="700" textLength="{tl:.1f}" '
        f'lengthAdjust="spacing" fill="{t["title"]}">{escape(label)}</text>',
        f'<path d="M{line_start:.1f} 13.1H{line_end:.1f}" stroke="{t["border"]}"/>',
        f'<text x="{W}" y="16" font-family="{MONO}" font-size="8.0" letter-spacing="0.85" '
        f'text-anchor="end" fill="{t["muted"]}">{escape(meta)}</text>',
    ])
    return svg(W, H, title, body)


def project_card(p, mode):
    t = THEMES[mode]
    la, lt, da, dt = ACCENTS[p["accent"]]
    accent, tint = (la, lt) if mode == "light" else (da, dt)
    W, H = CARD_W, CARD_H
    slug = p["slug"]

    kind, btext = p["badge"]
    parts = [
        f'<defs>',
        f'  <clipPath id="c-{slug}-{mode}"><rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="9"/></clipPath>',
        f'  <linearGradient id="top-{slug}-{mode}" x1="0" y1="0" x2="1" y2="0">'
        f'    <stop stop-color="{accent}" stop-opacity=".9"/>'
        f'    <stop offset=".6" stop-color="{accent}" stop-opacity=".18"/>'
        f'    <stop offset="1" stop-color="{accent}" stop-opacity="0"/>'
        f'  </linearGradient>',
        f'</defs>',
        f'<g clip-path="url(#c-{slug}-{mode})">',
        f'  <rect x=".5" y=".5" width="{W-1}" height="{H-1}" fill="{t["bg"]}"/>',
        f'  <rect x="0" y="0" width="{W}" height="2" fill="url(#top-{slug}-{mode})"/>',
        f'</g>',
        f'<rect x=".5" y=".5" width="{W-1}" height="{H-1}" rx="9" fill="none" stroke="{t["border"]}"/>',
        # Header: compact 21x21 tinted icon tile + crisp title + subtle ↗
        f'<rect x="11" y="10" width="21" height="21" rx="6" fill="{tint}"/>',
        icon(p["icon"], accent, 15.25, 14.25, size=12.5, width=2.1),
        f'<text x="38" y="24.5" font-size="11.6" font-weight="700" fill="{t["title"]}">{escape(p["title"])}</text>',
        f'<path d="M{W-16.5} 18.5l4.4-4.4M{W-15.4} 14.1H{W-12.1}v3.3" fill="none" stroke="{t["muted"]}" '
        f'stroke-width="1.25" stroke-linecap="round" stroke-linejoin="round" opacity=".75"/>',
    ]

    title_end = 38 + text_width(p["title"], 11.6, bold=True)
    assert title_end <= W - 21, f"Title overflow on {slug}: {title_end:.1f} > {W - 21}"

    # Two concise body lines
    for i, line in enumerate(p["lines"]):
        lw = text_width(line, 9.7)
        assert 11 + lw <= W - 10, f"Line too wide on {slug} ({lw:.1f}px): {line}"
        parts.append(
            f'<text x="11" y="{42.5 + 12.2 * i:.1f}" font-size="9.7" fill="{t["text"]}">{escape(line)}</text>'
        )

    # Subtle bottom rule + dense footer: accent dot + stack on left, star/status on right
    parts.extend([
        f'<path d="M11 61.5H{W-11}" stroke="{t["divider"]}" stroke-width=".85"/>',
        f'<circle cx="14.2" cy="71.2" r="2.6" fill="{accent}"/>',
        f'<text x="20.5" y="74.2" font-size="8.6" fill="{t["muted"]}">{escape(p["stack"])}</text>',
    ])

    if kind == "star":
        parts.append(
            f'<text x="{W-11}" y="74.2" font-size="8.7" font-weight="700" '
            f'text-anchor="end" fill="{t["gold_text"]}">{escape(btext)}</text>'
        )
        badge_w = text_width(btext, 8.7, bold=True)
    elif kind == "live":
        bw = text_width(btext, 8.3, bold=True)
        dot_x = W - 11 - bw - 7.8
        parts.extend([
            f'<circle cx="{dot_x:.1f}" cy="71.2" r="2.0" fill="{t["live"]}"/>',
            f'<text x="{W-11}" y="74.2" font-size="8.3" font-weight="600" '
            f'text-anchor="end" fill="{t["live"]}">{escape(btext)}</text>',
        ])
        badge_w = bw + 11
    else:
        parts.append(
            f'<text x="{W-11}" y="74.2" font-size="8.3" '
            f'text-anchor="end" fill="{t["muted"]}">{escape(btext)}</text>'
        )
        badge_w = text_width(btext, 8.3)

    stack_end = 20.5 + text_width(p["stack"], 8.6)
    assert stack_end + 8 <= W - 11 - badge_w, f"Footer collision on {slug}: {stack_end:.1f} vs {W-11-badge_w:.1f}"

    label = f'{p["title"]} ({p["stack"]}, {btext}): {" ".join(p["lines"])}'
    return svg(W + CARD_GAP_X, H + CARD_GAP_Y, label, "\n".join(parts))


def main():
    OUT.mkdir(exist_ok=True)
    expected_ui = set()

    (ROOT / "profile-banner.svg").write_text(profile_banner("light"), encoding="utf-8")
    (ROOT / "profile-banner-dark.svg").write_text(profile_banner("dark"), encoding="utf-8")

    for mode in THEMES:
        for p in PROJECTS:
            fname = f'project-{p["slug"]}-{mode}.svg'
            (OUT / fname).write_text(project_card(p, mode), encoding="utf-8")
            expected_ui.add(fname)

        for slug, title, meta in SECTIONS:
            fname = f"section-{slug}-{mode}.svg"
            (OUT / fname).write_text(section(title, meta, mode), encoding="utf-8")
            expected_ui.add(fname)

        for slug, icon_name, label, primary in LINKS:
            fname = f"link-{slug}-{mode}.svg"
            (OUT / fname).write_text(link_button(icon_name, label, primary, mode), encoding="utf-8")
            expected_ui.add(fname)

    removed = []
    for existing in OUT.glob("*.svg"):
        if existing.name not in expected_ui:
            existing.unlink()
            removed.append(existing.name)

    print(f"wrote 2 banners + {len(expected_ui)} UI files to {OUT}")
    if removed:
        print(f"removed {len(removed)} stale files: {', '.join(sorted(removed))}")


if __name__ == "__main__":
    main()
