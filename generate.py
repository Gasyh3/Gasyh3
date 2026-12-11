#!/usr/bin/env python3
"""Génère les visuels SVG du profil GitHub (DA « Mission Control × Constellations »).

Bibliothèque standard uniquement (Python 3.12+).

    python generate.py              # réutilise data.json si GH_TOKEN est absent
    GH_TOKEN=xxx python generate.py # rafraîchit data.json via l'API GraphQL GitHub

Tous les textes et réglages sont dans CONFIG ci-dessous.
"""
from __future__ import annotations

import datetime as dt
import html
import json
import math
import os
import random
import sys
import urllib.error
import urllib.request
from pathlib import Path

# ════════════════════════════════════════════════════════════════════════════
# CONFIG — tout ce qui se modifie à la main est ici
# ════════════════════════════════════════════════════════════════════════════
CONFIG = {
    "login": "Gasyh3",
    "seed": 2604,  # graine fixe : le visuel ne change que si les données changent

    # ── Identité ────────────────────────────────────────────────────────────
    "name": "Kevin Rakotoniaina",
    "monogram": "KR",
    "mission_id": "MISSION KR-01",
    "status": "SYSTÈMES NOMINAUX",
    "role": "Développeur fullstack · Architecte logiciel · Île-de-France",
    "prompt_path": "~/mission-control",
    "prompt_cmd": "whoami",
    "taglines": [
        "React + TypeScript au quotidien",
        "Du code qu'on relit sans grimacer",
        "Big Data & IA à mes heures perdues",
        "Fan de NBA, accessoirement",
    ],

    # ── Libellés de télémétrie (hero) ───────────────────────────────────────
    "telemetry_labels": {
        "contributions": ("CONTRIBUTIONS", "12 MOIS"),
        "repos": ("DÉPÔTS PUBLICS", ""),
        "languages": ("LANGAGES", ""),
        "followers": ("FOLLOWERS", ""),
    },

    # ── À propos : journal de transmission (**mot** = mis en évidence) ──────
    "about": {
        "title": "JOURNAL DE TRANSMISSION",
        "channel": "CANAL 01 · LIAISON ÉTABLIE",
        "ground": "CONTRÔLE SOL",
        "ship": "KR-01",
        "footer": "FIN DU JOURNAL · CANAL OUVERT",
        "exchanges": [
            ("Statut actuel ?",
             "Je conçois des **applications web et mobiles**. **TypeScript** et "
             "**architecture propre**, toujours."),
            ("Secteur en exploration ?",
             "**Big Data & Machine Learning** (Spark, Kafka, PyTorch), au cœur de mon "
             "**MSc à EPITECH**."),
            ("Missions accomplies ?",
             "Une base **JS migrée vers TypeScript** sans casse, un **ERP conçu de zéro**, "
             "une **appli mobile** menée de la spec à la livraison."),
            ("Prochaine destination ?",
             "Des **équipes exigeantes**, des **problèmes qui résistent**. "
             "Ouvert à un **CDI**."),
        ],
    },

    # ── Stack : carte des constellations ────────────────────────────────────
    "stack": {
        "title": "CARTE DES CONSTELLATIONS",
        "groups": [
            ("AU QUOTIDIEN", ["TypeScript", "React", "Next.js", "Node.js", "Go", "Tailwind"]),
            ("BACK-END & DONNÉES", ["Java", "Python", "PostgreSQL", "MongoDB", "Kafka", "Spark"]),
            ("OUTILLAGE", ["Docker", "Kubernetes", "GitHub Actions", "Figma"]),
        ],
        # easter egg : icônes dessinées (basket, guitar, gamepad, manga)
        "offduty": ("HORS MISSION", [
            ("basket", "BASKET"), ("guitar", "GUITARE"), ("gamepad", "JEU VIDÉO"), ("manga", "J-POP & MANGA"),
        ]),
    },

    # ── Télémétrie ──────────────────────────────────────────────────────────
    "telemetry": {
        "title": "TÉLÉMÉTRIE",
        "source": "SOURCE · API GITHUB · 12 MOIS",
        "instruments": "INSTRUMENTS",
        "languages": "LANGAGES",
        "top_languages": 6,
        "others": "Autres",
        "gauges": [("contributions", "CONTRIBUTIONS"), ("repos", "DÉPÔTS"), ("stars", "STARS"), ("followers", "FOLLOWERS")],
        # (clé, libellé, unité au singulier, unité au pluriel)
        "readouts": [("streak_current", "SÉRIE EN COURS", "JOUR", "JOURS"),
                     ("streak_longest", "PLUS LONGUE SÉRIE", "JOUR", "JOURS"),
                     ("active_days", "JOURS ACTIFS", "/ 12 MOIS", "/ 12 MOIS")],
    },

    # ── Carte stellaire des contributions ───────────────────────────────────
    "starmap": {
        "title": "CARTE STELLAIRE DES CONTRIBUTIONS",
        "hint": "1 ÉTOILE = 1 JOUR",
        "months": ["JAN", "FÉV", "MAR", "AVR", "MAI", "JUN", "JUL", "AOÛ", "SEP", "OCT", "NOV", "DÉC"],
        "days": {0: "LUN", 2: "MER", 4: "VEN"},
        "less": "MOINS", "more": "PLUS",
    },

    # ── Projets : fiches mission (2 par ligne) ─────────────────────────────
    "projects": [
        {
            "file": "mission-01.svg",
            "name": "3D gestion",
            "description": "CRM de prospection façon jeu de gestion : une tour de 7 pièces, "
                           "une par étape du pipeline.",
            "stack": ["React", "Three.js", "React Three Fiber", "Vite"],
            "tags": ["CRM", "3D", "GAMIFICATION"],
            "status": "DÉMO EN LIGNE",
            "url": "https://yonkodemogestion.duckdns.org/",
        },
        {
            "file": "mission-02.svg",
            "name": "Portfolio 2025",
            "description": "Mon terrain de jeu front-end : un portfolio personnel en Next.js "
                           "et Tailwind, déployé sur Vercel.",
            "stack": ["Next.js", "TypeScript", "Tailwind"],
            "tags": ["FRONT-END", "UI"],
            "status": "EN LIGNE",
            "url": "https://github.com/Gasyh3/portfolio-2025",
            "display_url": "kevin-rakotoniaina.vercel.app",
        },
    ],

    # ── Contacts : cartes « ouvrir un canal » ──────────────────────────────
    "contacts": [
        {"file": "contact-linkedin.svg", "icon": "profile", "channel": "CANAL 01 · LINKEDIN",
         "value": "linkedin.com/in/rakoto-kevin", "hint": "Parcours, recommandations, messages",
         "url": "https://www.linkedin.com/in/rakoto-kevin/"},
        {"file": "contact-email.svg", "icon": "mail", "channel": "CANAL 02 · EMAIL",
         "value": "kevin.rakotoniaina@epitech.eu", "hint": "Réponse sous 48 h",
         "url": "mailto:kevin.rakotoniaina@epitech.eu"},
    ],

    # ── Titres de section (fichier, index, titre, sous-titre HUD) ──────────
    "sections": [
        ("stack", "01", "Compétences", "CARTE DES CONSTELLATIONS"),
        ("telemetrie", "02", "Activité", "TÉLÉMÉTRIE GITHUB"),
        ("projets", "03", "Projets", "MISSIONS EN VITRINE"),
        ("contact", "04", "Contact", "OUVRIR UN CANAL"),
    ],

    # ── Pied de page ────────────────────────────────────────────────────────
    "footer": {
        "command": "echo $DEVISE",
        "motto": "Du code qu'on relit sans grimacer six mois plus tard",
        "end": "— FIN DE TRANSMISSION —",
    },

    # ── Palette (stricte) ───────────────────────────────────────────────────
    "palette": {
        "bg": "#05050A",       # fond (espace)
        "surface": "#0B0B14",  # panneaux
        "border": "#1E1B2E",   # bordures / grilles
        "text": "#F5F3FF",     # texte principal
        "text2": "#A1A1B5",    # texte secondaire
        "muted": "#5B5873",    # labels HUD
        "neon": "#A855F7",     # violet néon principal
        "violet": "#8B5CF6",   # violet secondaire
        "light": "#C4B5FD",    # violet clair
        "deep": "#3B0764",     # violet profond
    },

    # ── Polices (piles système uniquement) ──────────────────────────────────
    "font_sans": "'Segoe UI', -apple-system, Inter, Helvetica, Arial, sans-serif",
    "font_mono": "ui-monospace, 'SFMono-Regular', Consolas, 'Liberation Mono', Menlo, monospace",
}

ROOT = Path(__file__).resolve().parent
ASSETS = ROOT / "assets"
DATA_FILE = ROOT / "data.json"
P = CONFIG["palette"]
MONO_EM = 0.6  # largeur d'un caractère mono, en em

# ════════════════════════════════════════════════════════════════════════════
# Données : API GraphQL GitHub, repli sur data.json
# ════════════════════════════════════════════════════════════════════════════
GRAPHQL_QUERY = """
query($login: String!, $from: DateTime!, $to: DateTime!, $cursor: String) {
  user(login: $login) {
    followers { totalCount }
    publicRepos: repositories(privacy: PUBLIC, ownerAffiliations: OWNER) { totalCount }
    repositories(first: 100, after: $cursor, privacy: PUBLIC, ownerAffiliations: OWNER, isFork: false) {
      pageInfo { hasNextPage endCursor }
      nodes {
        name
        stargazerCount
        languages(first: 25, orderBy: {field: SIZE, direction: DESC}) { edges { size node { name } } }
      }
    }
    contributionsCollection(from: $from, to: $to) {
      contributionCalendar {
        totalContributions
        weeks { contributionDays { date contributionCount } }
      }
    }
  }
}
"""


def _graphql(token: str, variables: dict) -> dict:
    body = json.dumps({"query": GRAPHQL_QUERY, "variables": variables}).encode()
    req = urllib.request.Request(
        "https://api.github.com/graphql",
        data=body,
        headers={
            "Authorization": f"bearer {token}",
            "Content-Type": "application/json",
            "User-Agent": "profile-generator",
        },
    )
    with urllib.request.urlopen(req, timeout=30) as resp:
        payload = json.load(resp)
    if payload.get("errors"):
        raise RuntimeError(payload["errors"][0].get("message", "erreur GraphQL"))
    return payload["data"]["user"]


def fetch_data(token: str) -> dict:
    login = CONFIG["login"]
    now = dt.datetime.now(dt.timezone.utc).replace(microsecond=0)
    variables = {
        "login": login,
        "from": (now - dt.timedelta(days=365)).isoformat(),
        "to": now.isoformat(),
        "cursor": None,
    }
    langs: dict[str, int] = {}
    stars = 0
    first = None
    while True:
        user = _graphql(token, variables)
        first = first or user
        repos = user["repositories"]
        for repo in repos["nodes"]:
            stars += repo["stargazerCount"]
            if repo["name"].lower() == login.lower():  # repo de profil exclu
                continue
            for edge in repo["languages"]["edges"]:
                name = edge["node"]["name"]
                langs[name] = langs.get(name, 0) + edge["size"]
        if not repos["pageInfo"]["hasNextPage"]:
            break
        variables["cursor"] = repos["pageInfo"]["endCursor"]

    cal = first["contributionsCollection"]["contributionCalendar"]
    calendar = [
        {"date": d["date"], "count": d["contributionCount"]}
        for w in cal["weeks"]
        for d in w["contributionDays"]
    ]
    return {
        "login": login,
        "followers": first["followers"]["totalCount"],
        "public_repos": first["publicRepos"]["totalCount"],
        "stars": stars,
        "languages": [{"name": k, "size": v} for k, v in sorted(langs.items(), key=lambda x: (-x[1], x[0]))],
        "total_contributions": cal["totalContributions"],
        "calendar": calendar,
    }


EMPTY_DATA = {
    "login": CONFIG["login"], "followers": 0, "public_repos": 0, "stars": 0,
    "languages": [], "total_contributions": 0, "calendar": [],
}


def load_data() -> dict:
    """Ne lève jamais d'exception : API → data.json → valeurs vides."""
    token = os.environ.get("GH_TOKEN", "").strip()
    if token:
        try:
            data = fetch_data(token)
            DATA_FILE.write_text(json.dumps(data, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
            print("✓ données rafraîchies depuis l'API GitHub")
            return data
        except (urllib.error.URLError, TimeoutError, OSError, RuntimeError, KeyError, TypeError, ValueError) as exc:
            print(f"! API GitHub indisponible ({exc}) — repli sur data.json", file=sys.stderr)
    else:
        print("· pas de GH_TOKEN — utilisation de data.json")
    try:
        return {**EMPTY_DATA, **json.loads(DATA_FILE.read_text(encoding="utf-8"))}
    except (OSError, ValueError) as exc:
        print(f"! data.json illisible ({exc}) — valeurs vides", file=sys.stderr)
        return dict(EMPTY_DATA)


def compute_stats(data: dict) -> dict:
    cal = sorted(data.get("calendar") or [], key=lambda d: d["date"])
    counts = [d["count"] for d in cal]
    longest = run = 0
    for c in counts:
        run = run + 1 if c > 0 else 0
        longest = max(longest, run)
    current = 0
    tail = counts[:-1] if counts and counts[-1] == 0 else counts  # aujourd'hui pas encore actif ≠ série cassée
    for c in reversed(tail):
        if c == 0:
            break
        current += 1
    langs = data.get("languages") or []
    return {
        "contributions": data.get("total_contributions", sum(counts)),
        "repos": data.get("public_repos", 0),
        "stars": data.get("stars", 0),
        "followers": data.get("followers", 0),
        "languages": len(langs),
        "streak_current": current,
        "streak_longest": longest,
        "active_days": sum(1 for c in counts if c > 0),
    }


# ════════════════════════════════════════════════════════════════════════════
# Utilitaires SVG
# ════════════════════════════════════════════════════════════════════════════
def esc(s) -> str:
    return html.escape(str(s), quote=True)


def fmt_int(n: int) -> str:
    return f"{int(n):,}".replace(",", " ")


def f(x: float) -> str:
    """Nombre compact pour les attributs."""
    s = f"{x:.2f}".rstrip("0").rstrip(".")
    return "0" if s == "-0" else s


_NARROW = set("iIljt.,;:!|'’ ()[]f")
_WIDE = set("mwMW@%")


def text_width(s: str, size: float, mono: bool = False, bold: bool = False, spacing: float = 0) -> float:
    """Largeur estimée d'un texte (px)."""
    if mono:
        w = len(s) * MONO_EM * size
    else:
        em = 0.0
        for ch in s:
            if ch in _NARROW:
                em += 0.32
            elif ch in _WIDE:
                em += 0.9
            elif ch.isupper() or ch.isdigit():
                em += 0.68
            else:
                em += 0.58
        w = em * size * (1.1 if bold else 1.0)
    return w + spacing * len(s)


def fit(s: str, max_w: float, size: float, **kw) -> str:
    """Coupe proprement un texte trop long (et le signale)."""
    if text_width(s, size, **kw) <= max_w:
        return s
    out = s
    while out and text_width(out + "…", size, **kw) > max_w:
        out = out[:-1]
    print(f"! texte coupé : « {s} » → « {out.rstrip()}… »", file=sys.stderr)
    return out.rstrip() + "…"


def svg_doc(pid: str, w: int, h: int, title: str, desc: str, css: str, defs: str, body: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 {w} {h}" width="{w}" height="{h}" '
        f'role="img" aria-labelledby="{pid}-t {pid}-d">'
        f'<title id="{pid}-t">{esc(title)}</title><desc id="{pid}-d">{esc(desc)}</desc>'
        f"<style>{base_css(pid)}{css}</style><defs>{defs}</defs>{body}</svg>\n"
    )


def base_css(pid: str) -> str:
    return (
        f".{pid}-s{{font-family:{CONFIG['font_sans']}}}"
        f".{pid}-m{{font-family:{CONFIG['font_mono']}}}"
        f".{pid}-rv{{opacity:0;animation:{pid}-in .8s cubic-bezier(.2,.7,.2,1) forwards}}"
        f"@keyframes {pid}-in{{from{{opacity:0;transform:translateY(8px)}}to{{opacity:1;transform:translateY(0)}}}}"
        f".{pid}-fd{{opacity:0;animation:{pid}-fade 1.2s ease-out forwards}}"
        f"@keyframes {pid}-fade{{to{{opacity:1}}}}"
        f".{pid}-still{{display:none}}"
        f".{pid}-dr{{animation:{pid}-draw 1.4s cubic-bezier(.4,0,.2,1) forwards}}"
        f"@keyframes {pid}-draw{{to{{stroke-dashoffset:0}}}}"
        "@media (prefers-reduced-motion: reduce){"
        f".{pid}-rv,.{pid}-fd,.{pid}-dr{{animation:none!important;opacity:1!important;"
        "transform:none!important;stroke-dashoffset:0!important}"
        f".{pid}-live{{display:none}}.{pid}-still{{display:inline}}}}"
    )


def delay(s: float) -> str:
    return f' style="animation-delay:{s:.2f}s"'


def glow_filter(pid: str, std: float = 3.5, strength: float = 0.4) -> str:
    return (
        f'<filter id="{pid}-glow" x="-30%" y="-60%" width="160%" height="220%">'
        f'<feGaussianBlur in="SourceGraphic" stdDeviation="{std}" result="b"/>'
        f'<feColorMatrix in="b" type="matrix" values="1 0 0 0 0 0 1 0 0 0 0 0 1 0 0 0 0 0 {strength} 0" result="g"/>'
        '<feMerge><feMergeNode in="g"/><feMergeNode in="SourceGraphic"/></feMerge></filter>'
    )


def title_gradient(pid: str) -> str:
    return (
        f'<linearGradient id="{pid}-tg" x1="0" y1="0" x2="1" y2="0">'
        f'<stop offset="0" stop-color="{P["text"]}"/><stop offset=".55" stop-color="{P["light"]}"/>'
        f'<stop offset="1" stop-color="{P["neon"]}"/></linearGradient>'
    )


def card_frame(pid: str, w: int, h: int, rx: int = 16) -> tuple[str, str]:
    """(defs, fond) : fond spatial arrondi + clipPath du cadre."""
    defs = f'<clipPath id="{pid}-clip"><rect width="{w}" height="{h}" rx="{rx}"/></clipPath>'
    bg = f'<rect width="{w}" height="{h}" rx="{rx}" fill="{P["bg"]}"/>'
    return defs, bg


def card_border(w: int, h: int, rx: int = 16) -> str:
    return f'<rect x=".5" y=".5" width="{w - 1}" height="{h - 1}" rx="{rx - .5}" fill="none" stroke="{P["border"]}"/>'


def hud_corners(w: float, h: float, inset: float = 10, size: float = 14, x0: float = 0, y0: float = 0,
                color: str | None = None, opacity: float = .75) -> str:
    """Coins de cadre en équerre."""
    c = color or P["neon"]
    l, t, r, b = x0 + inset, y0 + inset, x0 + w - inset, y0 + h - inset
    d = (f"M{f(l)} {f(t + size)}V{f(t)}H{f(l + size)}"
         f"M{f(r - size)} {f(t)}H{f(r)}V{f(t + size)}"
         f"M{f(r)} {f(b - size)}V{f(b)}H{f(r - size)}"
         f"M{f(l + size)} {f(b)}H{f(l)}V{f(b - size)}")
    return f'<path d="{d}" fill="none" stroke="{c}" stroke-width="1.4" stroke-opacity="{opacity}"/>'


def star_dots(rng: random.Random, n: int, w: float, h: float, r: tuple, op: tuple,
              light_ratio: float = .25, avoid=None) -> str:
    out = []
    while len(out) < n:
        col = P["light"] if rng.random() < light_ratio else P["text"]
        x, y = rng.uniform(0, w), rng.uniform(0, h)
        if avoid and avoid(x, y):
            continue
        out.append(f'<circle cx="{f(x)}" cy="{f(y)}" '
                   f'r="{f(rng.uniform(*r))}" fill="{col}" opacity="{f(rng.uniform(*op))}"/>')
    return "".join(out)


def twinkles(rng: random.Random, n: int, w: float, h: float, avoid=None) -> str:
    """Étoiles qui scintillent doucement (SMIL, durées/débuts seedés)."""
    out = []
    while len(out) < n:
        x, y = rng.uniform(8, w - 8), rng.uniform(8, h - 8)
        if avoid and avoid(x, y):
            continue
        lo, hi = rng.uniform(.15, .35), rng.uniform(.7, 1)
        dur, begin = rng.uniform(3.5, 7.5), rng.uniform(0, 6)
        col = P["light"] if rng.random() < .35 else P["text"]
        out.append(
            f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(rng.uniform(.8, 1.4))}" fill="{col}" opacity="{f(lo)}">'
            f'<animate attributeName="opacity" values="{f(lo)};{f(hi)};{f(lo)}" dur="{f(dur)}s" '
            f'begin="{f(begin)}s" repeatCount="indefinite"/></circle>')
    return "".join(out)


def polar(cx: float, cy: float, r: float, deg: float) -> tuple[float, float]:
    a = math.radians(deg)
    return cx + r * math.cos(a), cy + r * math.sin(a)


def space_backdrop(rng: random.Random, w: float, h: float, n: int = 45, n_twinkle: int = 6, avoid=None) -> str:
    """Champ d'étoiles discret commun à toutes les cartes (avoid(x, y) : zones de texte à épargner)."""
    return star_dots(rng, n, w, h, (.3, .9), (.12, .4), avoid=avoid) + twinkles(rng, n_twinkle, w, h, avoid)


def hud_rule(pid: str, x1: float, x2: float, y: float, ticks: int = 4) -> str:
    """Trait HUD qui se trace au chargement, avec petites graduations."""
    L = x2 - x1
    marks = "".join(f"M{f(x1 + L * i / ticks)} {f(y)}v-{4 if i in (0, ticks) else 2}" for i in range(ticks + 1))
    return (f'<path class="{pid}-dr" d="M{f(x1)} {f(y)}H{f(x2)}" stroke="{P["border"]}" '
            f'stroke-dasharray="{f(L)}" stroke-dashoffset="{f(L)}"/>'
            f'<path class="{pid}-fd" d="{marks}" stroke="{P["neon"]}" stroke-opacity=".6"/>')


def rich_tokens(s: str) -> list[tuple[str, bool, bool]]:
    """« du **gras**, ici » → [(mot, en_évidence, collé_au_précédent), …]"""
    out, prev = [], " "
    for i, part in enumerate(s.split("**")):
        for j, w in enumerate(part.split()):
            glue = j == 0 and bool(out) and not part[:1].isspace() and not prev[-1:].isspace()
            out.append((w, i % 2 == 1, glue))
        prev = part or prev
    return out


def _join(tokens) -> str:
    return "".join(("" if (i == 0 or g) else " ") + w for i, (w, _, g) in enumerate(tokens))


def wrap_rich(s: str, max_w: float, size: float, **kw) -> list[list[tuple[str, bool]]]:
    lines, cur = [], []
    for tok in rich_tokens(s):
        if cur and text_width(_join(cur + [tok]), size, bold=True, **kw) > max_w:
            lines.append(cur)
            cur = [(tok[0], tok[1], False)]
        else:
            cur.append(tok)
    if cur:
        lines.append(cur)
    return lines


def rich_tspans(line, hl_color: str, hl_weight: int = 600) -> str:
    """Segments consécutifs de même style ; l'espace séparateur reste hors des tspans."""
    parts = []
    for i, (w, hl, glue) in enumerate(line):
        sep = "" if (i == 0 or glue) else " "
        same = i and line[i - 1][1] == hl
        if hl:
            parts.append(sep + (f'<tspan fill="{hl_color}" font-weight="{hl_weight}">' if not same else "") + esc(w))
            if i == len(line) - 1 or not line[i + 1][1]:
                parts.append("</tspan>")
        else:
            parts.append(sep + esc(w))
    return "".join(parts)


def signal_bars(x: float, y: float, color: str, cls: str = "") -> list[str]:
    """Indicateur de signal : 4 barres croissantes, base sur y. Renvoie chaque barre."""
    return [f'<rect class="{cls}" x="{f(x + i * 3.6)}" y="{f(y - 3 - i * 2.2)}" width="2.2" '
            f'height="{f(3 + i * 2.2)}" rx=".6" fill="{color}"' for i in range(4)]


def write_svg(name: str, content: str) -> None:
    ASSETS.mkdir(exist_ok=True)
    path = ASSETS / name
    path.write_text(content, encoding="utf-8")
    kb = len(content.encode()) / 1024
    flag = "  ⚠ > 60 Ko" if kb > 60 else ""
    print(f"  {name:<24} {kb:6.1f} Ko{flag}")


# ════════════════════════════════════════════════════════════════════════════
# Carte : hero — console de mission
# ════════════════════════════════════════════════════════════════════════════
def typewriter_events(lines: list[str], type_step=.065, hold=2.4, erase_step=.03, erase_chunk=2, gap=.5):
    """Timeline commune (t, ligne, nb_caractères) pour clipPaths + curseur."""
    ev, t = [], 0.0
    for i, line in enumerate(lines):
        for k in range(len(line) + 1):
            ev.append((t, i, k))
            t += type_step
        t += hold
        k = len(line)
        while k > 0:
            k = max(0, k - erase_chunk)
            ev.append((t, i, k))
            t += erase_step
        t += gap
    ev.append((t, len(lines) - 1, 0))
    return ev, t


def render_hero(data: dict, stats: dict) -> str:
    pid, W, H = "hero", 840, 300
    rng = random.Random(CONFIG["seed"])
    frame_defs, bg = card_frame(pid, W, H)
    defs = [frame_defs, glow_filter(pid), title_gradient(pid)]
    body = [bg]
    scene = []  # contenu clippé au cadre

    # ── Nébuleuse (gradients statiques, hero seulement) ──
    defs.append(
        f'<radialGradient id="{pid}-neb1" cx="160" cy="150" r="260" gradientUnits="userSpaceOnUse">'
        f'<stop offset="0" stop-color="{P["deep"]}" stop-opacity=".55"/>'
        f'<stop offset=".55" stop-color="{P["deep"]}" stop-opacity=".18"/>'
        f'<stop offset="1" stop-color="{P["deep"]}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="{pid}-neb2" cx="0" cy="0" r="1" '
        f'gradientTransform="translate(690 40) rotate(-12) scale(260 110)">'
        f'<stop offset="0" stop-color="{P["deep"]}" stop-opacity=".45"/>'
        f'<stop offset="1" stop-color="{P["deep"]}" stop-opacity="0"/></radialGradient>'
        f'<radialGradient id="{pid}-neb3" cx="0" cy="0" r="1" '
        f'gradientTransform="translate(470 290) rotate(8) scale(220 70)">'
        f'<stop offset="0" stop-color="{P["violet"]}" stop-opacity=".10"/>'
        f'<stop offset="1" stop-color="{P["violet"]}" stop-opacity="0"/></radialGradient>'
    )
    scene.append(f'<rect width="{W}" height="{H}" fill="url(#{pid}-neb1)"/>'
                 f'<rect width="{W}" height="{H}" fill="url(#{pid}-neb2)"/>'
                 f'<rect width="{W}" height="{H}" fill="url(#{pid}-neb3)"/>')

    # ── Champ d'étoiles en parallaxe (3 couches, chacune dupliquée via <use>) ──
    layers = [  # (n, rayon, opacité, durée d'un tour)
        (52, (.35, .7), (.2, .45), 300),
        (30, (.55, 1.0), (.3, .6), 180),
        (14, (.85, 1.4), (.45, .8), 110),
    ]
    for i, (n, r, op, dur) in enumerate(layers):
        defs.append(f'<g id="{pid}-l{i}">{star_dots(rng, n, W, H, r, op)}</g>')
        scene.append(
            f'<g><use href="#{pid}-l{i}"/><use href="#{pid}-l{i}" x="{W}"/>'
            f'<animateTransform attributeName="transform" type="translate" from="0 0" to="-{W} 0" '
            f'dur="{dur}s" repeatCount="indefinite"/></g>')
    scene.append(twinkles(rng, 14, W, H))

    # ── Étoile filante occasionnelle ──
    sx0, sy0, sx1, sy1 = 390, 10, 640, 44
    ang = math.degrees(math.atan2(sy1 - sy0, sx1 - sx0))
    defs.append(f'<linearGradient id="{pid}-shoot" x1="0" y1="0" x2="1" y2="0">'
                f'<stop offset="0" stop-color="{P["light"]}" stop-opacity="0"/>'
                f'<stop offset="1" stop-color="{P["text"]}"/></linearGradient>')
    scene.append(
        f'<g opacity="0"><g transform="rotate({f(ang)})">'
        f'<rect x="-70" y="-.7" width="70" height="1.4" rx=".7" fill="url(#{pid}-shoot)"/>'
        f'<circle r="1.4" fill="{P["text"]}"/></g>'
        f'<animateTransform attributeName="transform" type="translate" values="{sx0} {sy0};{sx1} {sy1};{sx1} {sy1}" '
        f'keyTimes="0;.075;1" dur="16s" begin="5s" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values="0;1;0;0" keyTimes="0;.02;.075;1" dur="16s" begin="5s" '
        f'repeatCount="indefinite"/></g>')

    # ── Scanline très légère ──
    defs.append(f'<linearGradient id="{pid}-scan" x1="0" y1="0" x2="0" y2="1">'
                f'<stop offset="0" stop-color="{P["neon"]}" stop-opacity="0"/>'
                f'<stop offset=".5" stop-color="{P["neon"]}" stop-opacity=".05"/>'
                f'<stop offset="1" stop-color="{P["neon"]}" stop-opacity="0"/></linearGradient>')
    scene.append(
        f'<rect y="-40" width="{W}" height="40" fill="url(#{pid}-scan)">'
        f'<animate attributeName="y" from="-40" to="{H}" dur="11s" repeatCount="indefinite"/></rect>')

    # ── Radar / scope ──
    cx, cy, R = 160, 150, 104
    radar = []
    defs.append(f'<radialGradient id="{pid}-scope" cx="{cx}" cy="{cy}" r="{R}" gradientUnits="userSpaceOnUse">'
                f'<stop offset="0" stop-color="{P["deep"]}" stop-opacity=".35"/>'
                f'<stop offset="1" stop-color="{P["bg"]}" stop-opacity=".55"/></radialGradient>')
    radar.append(f'<circle cx="{cx}" cy="{cy}" r="{R}" fill="url(#{pid}-scope)"/>')
    for rr in (R * .25, R * .5, R * .75):
        radar.append(f'<circle cx="{cx}" cy="{cy}" r="{f(rr)}" fill="none" stroke="{P["violet"]}" stroke-opacity=".2"/>')
    radar.append(
        f'<path d="M{cx - R} {cy}H{cx + R}M{cx} {cy - R}V{cy + R}" stroke="{P["violet"]}" stroke-opacity=".22" '
        f'stroke-dasharray="2 4"/>')
    ticks = []
    for deg in range(0, 360, 5):
        major = deg % 30 == 0
        x1, y1 = polar(cx, cy, R, deg)
        x2, y2 = polar(cx, cy, R - (7 if major else 3), deg)
        ticks.append(f"M{f(x1)} {f(y1)}L{f(x2)} {f(y2)}")
    radar.append(f'<path d="{"".join(ticks)}" stroke="{P["text2"]}" stroke-opacity=".5" stroke-width=".8"/>')
    circ = 2 * math.pi * R
    radar.append(
        f'<circle class="{pid}-dr" cx="{cx}" cy="{cy}" r="{R}" fill="none" stroke="{P["violet"]}" '
        f'stroke-opacity=".7" stroke-width="1.2" stroke-dasharray="{f(circ)}" stroke-dashoffset="{f(circ)}" '
        f'transform="rotate(-90 {cx} {cy})"/>')
    # anneau HUD extérieur, rotation lente
    radar.append(
        f'<circle cx="{cx}" cy="{cy}" r="{R + 9}" fill="none" stroke="{P["neon"]}" stroke-opacity=".35" '
        f'stroke-dasharray="1 7 24 7"><animateTransform attributeName="transform" type="rotate" '
        f'from="0 {cx} {cy}" to="-360 {cx} {cy}" dur="90s" repeatCount="indefinite"/></circle>')
    for lab, deg in (("000", -90), ("090", 0), ("180", 90), ("270", 180)):
        lx, ly = polar(cx, cy, R + 22, deg)
        radar.append(f'<text class="{pid}-m" x="{f(lx)}" y="{f(ly + 3)}" font-size="8" fill="{P["muted"]}" '
                     f'text-anchor="middle" letter-spacing="1">{lab}</text>')

    # faisceau de balayage : secteurs d'opacité croissante + bord d'attaque
    sweep_dur = 8
    sweep = []
    n_sec, span = 9, 45
    for i in range(n_sec):
        a1 = -span + i * span / n_sec
        a2 = a1 + span / n_sec + .4
        p1, p2 = polar(cx, cy, R - 1, a1), polar(cx, cy, R - 1, a2)
        sweep.append(f'<path d="M{cx} {cy}L{f(p1[0])} {f(p1[1])}A{R - 1} {R - 1} 0 0 1 {f(p2[0])} {f(p2[1])}Z" '
                     f'fill="{P["neon"]}" fill-opacity="{f(.02 + .3 * ((i + 1) / n_sec) ** 2)}"/>')
    ex, ey = polar(cx, cy, R - 1, 0)
    sweep.append(f'<path d="M{cx} {cy}L{f(ex)} {f(ey)}" stroke="{P["light"]}" stroke-opacity=".85" stroke-width="1.2"/>')
    radar.append(
        f'<g>{"".join(sweep)}<animateTransform attributeName="transform" type="rotate" from="0 {cx} {cy}" '
        f'to="360 {cx} {cy}" dur="{sweep_dur}s" repeatCount="indefinite"/></g>')

    # blips : s'allument au passage du faisceau puis s'estompent
    decay, low = .32, .1
    for _ in range(5):
        deg = rng.uniform(0, 360)
        rad = rng.uniform(R * .28, R * .88)
        bx, by = polar(cx, cy, rad, deg)
        ph = deg / 360

        def o(x, ph=ph):
            return low + (1 - low) * max(0.0, 1 - ((x - ph) % 1) / decay)

        pts = sorted({0.0, 1.0, round(ph, 4), round(max(ph - .004, 0), 4), round((ph + decay) % 1, 4)})
        vals = [1.0 if abs(p - round(ph, 4)) < 1e-9 else o(p) for p in pts]
        radar.append(
            f'<g opacity="{f(o(0))}"><circle cx="{f(bx)}" cy="{f(by)}" r="2.2" fill="{P["text"]}"/>'
            f'<circle cx="{f(bx)}" cy="{f(by)}" r="5.5" fill="none" stroke="{P["neon"]}" stroke-opacity=".8"/>'
            f'<animate attributeName="opacity" values="{";".join(f(v) for v in vals)}" '
            f'keyTimes="{";".join(f(p) for p in pts)}" dur="{sweep_dur}s" repeatCount="indefinite"/></g>')

    # monogramme central
    radar.append(
        f'<circle cx="{cx}" cy="{cy}" r="23" fill="{P["surface"]}" stroke="{P["neon"]}" stroke-opacity=".8"/>'
        f'<text class="{pid}-s" x="{cx}" y="{cy + 7}" text-anchor="middle" font-size="20" font-weight="800" '
        f'letter-spacing="1" fill="url(#{pid}-tg)" filter="url(#{pid}-glow)">{esc(CONFIG["monogram"])}</text>')
    scene.append(f'<g class="{pid}-fd">{"".join(radar)}</g>')

    # ── Graduation verticale entre radar et texte ──
    gx = 298
    gt = []
    for y in range(44, 268, 8):
        long = (y - 44) % 40 == 0
        gt.append(f"M{gx} {y}h{6 if long else 3}")
    scene.append(f'<path class="{pid}-fd" d="{"".join(gt)}" stroke="{P["muted"]}" stroke-opacity=".7" stroke-width=".8"/>')

    # ── Colonne de droite ──
    X, XR = 324, 812
    col_w = XR - X
    right = []
    # en-tête HUD
    right.append(f'<text class="{pid}-m {pid}-rv"{delay(.1)} x="{X}" y="52" font-size="10" letter-spacing="3" '
                 f'fill="{P["muted"]}">{esc(CONFIG["mission_id"])}</text>')
    status = CONFIG["status"]
    sw = text_width(status, 10, mono=True, spacing=2)
    dot_x = XR - sw - 10
    right.append(
        f'<g class="{pid}-rv"{delay(.1)}>'
        f'<circle cx="{f(dot_x)}" cy="48.5" r="6" fill="{P["neon"]}" opacity=".18"/>'
        f'<circle cx="{f(dot_x)}" cy="48.5" r="3" fill="{P["neon"]}">'
        f'<animate attributeName="opacity" values="1;.45;1" dur="3.2s" repeatCount="indefinite"/></circle>'
        f'<text class="{pid}-m" x="{XR}" y="52" font-size="10" letter-spacing="2" text-anchor="end" '
        f'fill="{P["text2"]}">{esc(status)}</text></g>')
    right.append(
        f'<path class="{pid}-dr" d="M{X} 64H{XR}" stroke="{P["border"]}" stroke-width="1" '
        f'stroke-dasharray="{col_w}" stroke-dashoffset="{col_w}"/>'
        f'<path class="{pid}-fd" d="M{X} 64v-4M{X + col_w / 4} 64v-2M{X + col_w / 2} 64v-3'
        f'M{X + 3 * col_w / 4} 64v-2M{XR} 64v-4" stroke="{P["neon"]}" stroke-opacity=".6"/>')

    # invite de commande
    path_s, cmd = CONFIG["prompt_path"], CONFIG["prompt_cmd"]
    right.append(
        f'<text class="{pid}-m {pid}-rv"{delay(.25)} x="{X}" y="92" font-size="14">'
        f'<tspan fill="{P["neon"]}">{esc(path_s)}</tspan><tspan fill="{P["muted"]}"> $ </tspan>'
        f'<tspan fill="{P["text"]}">{esc(cmd)}</tspan></text>')

    # nom
    name = fit(CONFIG["name"], col_w, 40, bold=True)
    right.append(
        f'<text class="{pid}-s {pid}-rv"{delay(.45)} x="{X - 2}" y="138" font-size="40" font-weight="700" '
        f'letter-spacing="-.5" fill="url(#{pid}-tg)" filter="url(#{pid}-glow)">{esc(name)}</text>')
    role = fit(CONFIG["role"], col_w, 14)
    right.append(f'<text class="{pid}-s {pid}-rv"{delay(.6)} x="{X}" y="164" font-size="14" '
                 f'fill="{P["text2"]}">{esc(role)}</text>')

    # machine à écrire (SMIL, clipPath + curseur sur keyTimes partagés)
    fs, ty = 16, 202
    cw = MONO_EM * fs
    tx = X + 20
    lines = [fit(t, XR - tx - 12, fs, mono=True) for t in CONFIG["taglines"]]
    ev, cycle = typewriter_events(lines)
    kt = ";".join(f"{t / cycle:.4f}" for t, _, _ in ev)
    begin = "1.1s"
    tw = [f'<text class="{pid}-m" x="{X}" y="{ty}" font-size="{fs}" fill="{P["neon"]}">&gt;</text>']
    for i, line in enumerate(lines):
        vals = ";".join(f(k * cw + (1 if k else 0)) if li == i else "0" for _, li, k in ev)
        defs.append(
            f'<clipPath id="{pid}-tw{i}"><rect x="{f(tx)}" y="{ty - fs}" width="0" height="{fs + 6}">'
            f'<animate attributeName="width" values="{vals}" keyTimes="{kt}" calcMode="discrete" '
            f'dur="{f(cycle)}s" begin="{begin}" repeatCount="indefinite"/></rect></clipPath>')
        tw.append(
            f'<text class="{pid}-m" x="{f(tx)}" y="{ty}" font-size="{fs}" fill="{P["text"]}" '
            f'textLength="{f(len(line) * cw)}" lengthAdjust="spacing" clip-path="url(#{pid}-tw{i})">'
            f'{esc(line)}</text>')
    cur_vals = ";".join(f(tx + k * cw + 2) for _, _, k in ev)
    tw.append(
        f'<rect x="{f(tx + 2)}" y="{ty - fs + 2}" width="{f(cw * .8)}" height="{fs + 1}" fill="{P["neon"]}" opacity=".85">'
        f'<animate attributeName="x" values="{cur_vals}" keyTimes="{kt}" calcMode="discrete" '
        f'dur="{f(cycle)}s" begin="{begin}" repeatCount="indefinite"/>'
        f'<animate attributeName="opacity" values=".85;.2" keyTimes="0;.55" calcMode="discrete" dur="1.1s" '
        f'repeatCount="indefinite"/></rect>')
    right.append(f'<g class="{pid}-rv"{delay(.8)}>{"".join(tw)}</g>')

    # barre de télémétrie
    py, ph_ = 222, 56
    right.append(
        f'<g class="{pid}-rv"{delay(.9)}><rect x="{X}" y="{py}" width="{col_w}" height="{ph_}" rx="6" '
        f'fill="{P["surface"]}" fill-opacity=".85" stroke="{P["border"]}"/>'
        f'{hud_corners(col_w, ph_, inset=-3, size=8, x0=X, y0=py, opacity=.55)}</g>')
    labels = CONFIG["telemetry_labels"]
    cells = [("contributions", stats["contributions"]), ("repos", stats["repos"]),
             ("languages", stats["languages"]), ("followers", stats["followers"])]
    cell_w = col_w / len(cells)
    for i, (key, val) in enumerate(cells):
        cx0 = X + i * cell_w
        lab, unit = labels[key]
        lab = fit(lab, cell_w - 24, 8.5, mono=True, spacing=1.6)
        sep = (f'<path d="M{f(cx0)} {py + 12}V{py + ph_ - 12}" stroke="{P["border"]}"/>' if i else "")
        val_s = fmt_int(val)
        unit_x = cx0 + 14 + text_width(val_s, 20, mono=True) + 6
        unit_s = (f'<text class="{pid}-m" x="{f(unit_x)}" y="{py + 44}" font-size="8.5" letter-spacing="1" '
                  f'fill="{P["muted"]}">{esc(unit)}</text>' if unit else "")
        right.append(
            f'<g class="{pid}-rv"{delay(1.05 + i * .15)}>{sep}'
            f'<text class="{pid}-m" x="{f(cx0 + 14)}" y="{py + 20}" font-size="8.5" letter-spacing="1.6" '
            f'fill="{P["muted"]}">{esc(lab)}</text>'
            f'<text class="{pid}-m" x="{f(cx0 + 14)}" y="{py + 44}" font-size="20" font-weight="700" '
            f'fill="{P["text"]}">{esc(val_s)}</text>{unit_s}</g>')
    scene.extend(right)

    body.append(f'<g clip-path="url(#{pid}-clip)">{"".join(scene)}</g>')
    body.append(hud_corners(W, H, inset=10, size=16))
    body.append(card_border(W, H))

    title = f"{CONFIG['name']} — console de mission"
    desc = (f"{CONFIG['name']}, {CONFIG['role']}. Accroches : {' ; '.join(CONFIG['taglines'])}. "
            f"Télémétrie : {stats['contributions']} contributions sur 12 mois, {stats['repos']} dépôts publics, "
            f"{stats['languages']} langages, {stats['followers']} followers.")
    return svg_doc(pid, W, H, title, desc, "", "".join(defs), "".join(body))


# ════════════════════════════════════════════════════════════════════════════
# Carte : à propos — journal de transmission
# ════════════════════════════════════════════════════════════════════════════
def render_about(data: dict, stats: dict) -> str:
    pid, W = "about", 840
    cfg = CONFIG["about"]
    rng = random.Random(CONFIG["seed"] + 1)

    X_BARS, X_LABEL, X_TEXT, X_END = 40, 66, 196, 806
    text_w = X_END - X_TEXT
    Q_SIZE, A_SIZE, A_LH = 13, 15, 22

    # mise en page (hauteur calculée)
    rows = []  # (y, kind, contenu)
    y = 96
    for q, a in cfg["exchanges"]:
        rows.append((y, "q", [[(fit(q, text_w, Q_SIZE, mono=True), False, False)]]))
        y += 26
        lines = wrap_rich(a, text_w, A_SIZE)
        rows.append((y, "a", lines))
        y += A_LH * len(lines) + 20
    H = int(y + 26)

    frame_defs, bg = card_frame(pid, W, H)
    defs = [frame_defs]
    scene = [space_backdrop(rng, W, H, n=40, avoid=lambda x, y: X_BARS - 8 < x < X_END + 8 and 24 < y < H - 14)]

    # en-tête
    scene.append(f'<text class="{pid}-m {pid}-rv" x="{X_BARS}" y="40" font-size="11" letter-spacing="3" '
                 f'fill="{P["text2"]}"><tspan fill="{P["neon"]}">//</tspan> {esc(cfg["title"])}</text>')
    ch = cfg["channel"]
    dot_x = X_END - text_width(ch, 10, mono=True, spacing=2) - 10
    scene.append(
        f'<g class="{pid}-rv"{delay(.1)}><circle cx="{f(dot_x)}" cy="36.5" r="3" fill="{P["neon"]}">'
        f'<animate attributeName="opacity" values="1;.45;1" dur="3.2s" repeatCount="indefinite"/></circle>'
        f'<text class="{pid}-m" x="{X_END}" y="40" font-size="10" letter-spacing="2" text-anchor="end" '
        f'fill="{P["muted"]}">{esc(ch)}</text></g>')
    scene.append(hud_rule(pid, X_BARS, X_END, 56))

    # rail vertical qui relie les messages
    rail_len = rows[-1][0] - rows[0][0]
    scene.append(f'<path class="{pid}-dr" d="M{X_BARS + 5} {rows[0][0] + 8}v{rail_len - 4}" stroke="{P["border"]}" '
                 f'stroke-dasharray="{rail_len}" stroke-dashoffset="{rail_len}" style="animation-delay:.3s"/>')

    # timeline SMIL : chaque ligne reçoit son signal, puis se révèle ; maintien ; fondu ; reprise
    C = 36.0
    t0, step, sig, reveal = .6, 1.2, .45, .8
    fade_a, fade_b = 33.5, 34.6

    def k(t):
        return f"{min(max(t / C, 0), 1):.4f}"

    live, still = [], []
    for i, (ry, kind, lines) in enumerate(rows):
        ti = t0 + i * step
        is_q = kind == "q"
        bar_col = P["text2"] if is_q else P["neon"]
        label = cfg["ground"] if is_q else cfg["ship"]
        scene.append(f'<text class="{pid}-m" x="{X_LABEL}" y="{ry}" font-size="10" letter-spacing="1.6" '
                     f'fill="{P["muted"] if is_q else P["neon"]}">{esc(label)}</text>')
        bars = signal_bars(X_BARS, ry, bar_col)
        still.append("".join(b + "/>" for b in bars))
        # barres de signal qui montent une à une
        for j, bar in enumerate(bars):
            tb = ti + j * sig / 4
            live.append(f'{bar} opacity=".15"><animate attributeName="opacity" values=".15;.15;1;1" '
                        f'keyTimes="0;{k(tb)};{k(tb + .08)};1" dur="{f(C)}s" repeatCount="indefinite"/></rect>')
        # lignes de texte révélées par un clipPath qui balaie la zone de texte
        for li, line in enumerate(lines):
            ly = ry + li * A_LH
            size = Q_SIZE if is_q else A_SIZE
            if is_q:
                txt = (f'<text class="{pid}-m" x="{X_TEXT}" y="{ly}" font-size="{Q_SIZE}" fill="{P["text2"]}">'
                       f'{esc(_join(line))}</text>')
            else:
                txt = (f'<text class="{pid}-s" x="{X_TEXT}" y="{ly}" font-size="{A_SIZE}" fill="{P["text"]}">'
                       f'{rich_tspans(line, P["light"])}</text>')
            ta = ti + sig + li * reveal * .6
            cid = f"{pid}-c{i}-{li}"
            defs.append(
                f'<clipPath id="{cid}"><rect x="{X_TEXT - 4}" y="{ly - size - 2}" width="0" height="{size + 10}">'
                f'<animate attributeName="width" values="0;0;{text_w + 30};{text_w + 30}" '
                f'keyTimes="0;{k(ta)};{k(ta + reveal)};1" dur="{f(C)}s" repeatCount="indefinite"/></rect></clipPath>')
            live.append(f'<g clip-path="url(#{cid})">{txt}</g>')
            still.append(txt)

    scene.append(
        f'<g class="{pid}-live"><g>{"".join(live)}<animate attributeName="opacity" values="1;1;0;0" '
        f'keyTimes="0;{k(fade_a)};{k(fade_b)};1" dur="{f(C)}s" repeatCount="indefinite"/></g></g>'
        f'<g class="{pid}-still">{"".join(still)}</g>')

    # pied de journal
    scene.append(f'<text class="{pid}-m {pid}-fd" x="{X_END}" y="{H - 22}" font-size="9" letter-spacing="2" '
                 f'text-anchor="end" fill="{P["muted"]}" style="animation-delay:1s">{esc(cfg["footer"])}</text>')
    scene.append(f'<path class="{pid}-fd" d="M{X_BARS} {H - 25}h10M{X_BARS + 14} {H - 25}h4" stroke="{P["neon"]}" '
                 f'stroke-opacity=".7" style="animation-delay:1s"/>')
    css = ""

    body = [bg, f'<g clip-path="url(#{pid}-clip)">{"".join(scene)}</g>',
            hud_corners(W, H, inset=10, size=16), card_border(W, H)]
    title = "À propos — journal de transmission"
    desc = " ".join(f"{q} {a.replace('**', '')}" for q, a in cfg["exchanges"])
    return svg_doc(pid, W, H, title, desc, css, "".join(defs), "".join(body))


# ════════════════════════════════════════════════════════════════════════════
# Carte : stack — carte des constellations
# ════════════════════════════════════════════════════════════════════════════
# Motifs normalisés (x, y dans la boîte de la constellation) et arêtes, par nombre d'étoiles
CONSTELLATION_SHAPES = {
    6: ([(.04, .30), (.30, .06), (.66, .20), (.46, .56), (.12, .86), (.78, .84)],
        [(0, 1), (1, 2), (2, 3), (3, 0), (3, 4), (3, 5)]),
    5: ([(.04, .40), (.32, .08), (.70, .26), (.50, .70), (.86, .86)], [(0, 1), (1, 2), (2, 3), (3, 0), (3, 4)]),
    4: ([(.04, .0), (.22, .36), (.06, .72), (.30, 1.06)], [(0, 1), (1, 2), (2, 3)]),
}


def constellation_layout(n: int) -> tuple[list, list]:
    if n in CONSTELLATION_SHAPES:
        return CONSTELLATION_SHAPES[n]
    pts = [(.5 + .45 * math.cos(2 * math.pi * i / n), .5 + .45 * math.sin(2 * math.pi * i / n)) for i in range(n)]
    return pts, [(i, i + 1) for i in range(n - 1)]


def hobby_icon(kind: str) -> str:
    """Icônes simples tracées en <path>, centrées sur (0, 0), ~22 px."""
    if kind == "basket":
        return ('<circle r="9"/><path d="M-9 0H9M0-9V9M-6.3-6.3Q-1.5 0-6.3 6.3M6.3-6.3Q1.5 0 6.3 6.3"/>')
    if kind == "guitar":
        return ('<g transform="rotate(35)"><circle cy="5" r="5.2"/><circle cy="-1.5" r="3.8"/>'
                '<circle cy="3.6" r="1.3"/><path d="M0-4V-14M-1.6-14h3.2v-2.6h-3.2zM-2.4 8.2h4.8"/></g>')
    if kind == "gamepad":
        return ('<path d="M-6-5.5H6Q9.5-5.5 10.2-2L11 4Q11.3 7.5 8.3 7.5Q6.6 7.5 5.2 4.5H-5.2Q-6.6 7.5-8.3 7.5'
                'Q-11.3 7.5-11 4L-10.2-2Q-9.5-5.5-6-5.5Z"/><path d="M-6-1.2v4M-8 .8h4"/>'
                '<circle cx="5" cy="-.6" r=".9"/><circle cx="7.4" cy="1.8" r=".9"/>')
    if kind == "manga":  # livre ouvert + croche (J-Pop)
        return ('<path d="M0-1Q-5-4-11-2.5V8Q-5 6.5 0 9.5Q5 6.5 11 8V-2.5Q5-4 0-1ZM0-1V9.5"/>'
                '<path d="M-7 1.5Q-4 .8-2.2 2M-7 4.5Q-4 3.8-2.2 5M2.2 2Q4 .8 7 1.5M2.2 5Q4 3.8 7 4.5"/>'
                '<path d="M8-6.5V-13Q11-12.5 12-10"/><ellipse cx="6.7" cy="-6.6" rx="1.6" ry="1.2"/>')
    return '<circle r="6"/>'


def render_stack(data: dict, stats: dict) -> str:
    pid, W, H = "stack", 840, 356
    cfg = CONFIG["stack"]
    rng = random.Random(CONFIG["seed"] + 2)
    frame_defs, bg = card_frame(pid, W, H)
    defs = [frame_defs,
            f'<radialGradient id="{pid}-halo"><stop offset="0" stop-color="{P["light"]}" stop-opacity=".75"/>'
            f'<stop offset=".35" stop-color="{P["neon"]}" stop-opacity=".35"/>'
            f'<stop offset="1" stop-color="{P["neon"]}" stop-opacity="0"/></radialGradient>']
    scene = []

    # fond : grille de carte céleste + écliptique + étoiles discrètes
    grid = "".join(f"M{x} 70V{H - 20}" for x in range(70, W, 70)) + "".join(f"M20 {y}H{W - 20}" for y in range(70, H - 10, 70))
    scene.append(f'<path d="{grid}" stroke="{P["border"]}" stroke-opacity=".55" stroke-width=".6"/>')
    ecl = "M20 300" + "".join(f"L{x} {f(250 - 70 * math.sin((x - 20) / (W - 40) * math.pi))}" for x in range(40, W - 19, 20))
    scene.append(f'<path d="{ecl}" fill="none" stroke="{P["violet"]}" stroke-opacity=".18" stroke-dasharray="2 6"/>')
    scene.append(star_dots(rng, 70, W, H, (.25, .7), (.1, .35)))

    # en-tête
    n_total = sum(len(items) for _, items in cfg["groups"])
    X0, X1 = 40, 800
    scene.append(f'<text class="{pid}-m {pid}-rv" x="{X0}" y="40" font-size="11" letter-spacing="3" '
                 f'fill="{P["text2"]}"><tspan fill="{P["neon"]}">//</tspan> {esc(cfg["title"])}</text>')
    scene.append(f'<text class="{pid}-m {pid}-rv"{delay(.1)} x="{X1}" y="40" font-size="10" letter-spacing="2" '
                 f'text-anchor="end" fill="{P["muted"]}">{n_total} TECHNOLOGIES · {len(cfg["groups"])} SECTEURS</text>')
    scene.append(hud_rule(pid, X0, X1, 56))

    # boîtes : (x, y, w, h) de chaque constellation
    boxes = [(48, 118, 196, 196), (318, 118, 196, 196), (586, 134, 196, 86)]
    occupied = []  # rectangles de texte posés, pour détecter les chevauchements

    def place(rect, what):
        x, y, w, h = rect
        for ox, oy, ow, oh, owhat in occupied:
            if x < ox + ow and ox < x + w and y < oy + oh and oy < y + h:
                print(f"! chevauchement : « {what} » / « {owhat} »", file=sys.stderr)
        occupied.append((x, y, w, h, what))

    for ci, ((gname, items), (bx, by, bw, bh)) in enumerate(zip(cfg["groups"], boxes)):
        base = .3 + ci * .55
        pts, edges = constellation_layout(len(items))
        stars = [(bx + px * bw + rng.uniform(-4, 4), by + py * bh + rng.uniform(-4, 4)) for px, py in pts]
        # nom de la constellation
        ly = boxes[0][1] - 34
        lab = fit(gname, 230, 10, mono=True, spacing=2.4)
        scene.append(
            f'<g class="{pid}-rv"{delay(base)}><path d="M{bx - 10} {ly + 6}V{ly - 6}H{bx - 4}" fill="none" '
            f'stroke="{P["neon"]}" stroke-opacity=".8"/>'
            f'<text class="{pid}-m" x="{bx}" y="{ly + 4}" font-size="10" letter-spacing="2.4" fill="{P["text2"]}">'
            f'{esc(lab)}</text>'
            f'<text class="{pid}-m" x="{bx}" y="{ly + 18}" font-size="8" letter-spacing="1.6" fill="{P["muted"]}">'
            f'C-{ci + 1:02d} · {len(items):02d} ÉTOILES</text></g>')
        # tracés
        for ei, (a, b) in enumerate(edges):
            (x1, y1), (x2, y2) = stars[a], stars[b]
            L = math.hypot(x2 - x1, y2 - y1)
            scene.append(
                f'<path class="{pid}-dr" d="M{f(x1)} {f(y1)}L{f(x2)} {f(y2)}" stroke="{P["light"]}" '
                f'stroke-opacity=".42" stroke-dasharray="{f(L)}" stroke-dashoffset="{f(L)}"'
                f'{delay(base + .35 + ei * .14)}/>')
        # étoiles + noms
        for si, ((sx, sy), name) in enumerate(zip(stars, items)):
            d = base + si * .09
            lo, hi = rng.uniform(.35, .5), rng.uniform(.8, 1)
            tw = (f'<circle cx="{f(sx)}" cy="{f(sy)}" r="11" fill="url(#{pid}-halo)" opacity="{f(lo)}">'
                  f'<animate attributeName="opacity" values="{f(lo)};{f(hi)};{f(lo)}" dur="{f(rng.uniform(3.5, 6.5))}s" '
                  f'begin="{f(rng.uniform(2, 6))}s" repeatCount="indefinite"/></circle>')
            right = pts[si][0] < (.7 if len(items) <= 4 else .6)
            tx = sx + (11 if right else -11)
            tw_w = text_width(name, 13, bold=True)
            place((tx if right else tx - tw_w, sy - 9, tw_w, 13), name)
            scene.append(
                f'<g class="{pid}-fd"{delay(d)}>{tw}'
                f'<circle cx="{f(sx)}" cy="{f(sy)}" r="2.6" fill="{P["text"]}"/>'
                f'<text class="{pid}-s" x="{f(tx)}" y="{f(sy + 4.5)}" font-size="13" font-weight="500" '
                f'fill="{P["text"]}" stroke="{P["bg"]}" stroke-width="4" stroke-linejoin="round" paint-order="stroke"{"" if right else " text-anchor=\"end\""}>{esc(name)}</text></g>')

    # easter egg : HORS MISSION
    oname, hobbies = cfg["offduty"]
    ox, oy, ow = 578, 288, 214
    base = .3 + len(cfg["groups"]) * .55
    scene.append(
        f'<g class="{pid}-rv"{delay(base)} opacity=".8"><path d="M{ox - 10} {oy - 28}V{oy - 40}H{ox - 4}" fill="none" '
        f'stroke="{P["muted"]}"/><text class="{pid}-m" x="{ox}" y="{oy - 30}" font-size="9" letter-spacing="2.4" '
        f'fill="{P["muted"]}">{esc(oname)}</text></g>')
    n = len(hobbies)
    centers = [(ox + 14 + i * (ow - 28) / max(n - 1, 1), oy) for i in range(n)]
    path = "M" + "L".join(f"{f(x)} {f(y)}" for x, y in centers)
    scene.append(f'<path class="{pid}-fd"{delay(base + .2)} d="{path}" fill="none" stroke="{P["muted"]}" '
                 f'stroke-opacity=".6" stroke-dasharray="1.5 4"/>')
    for i, ((kind, label), (cx, cy)) in enumerate(zip(hobbies, centers)):
        lab = fit(label, (ow - 28) / max(n - 1, 1), 7, mono=True, spacing=.4)
        scene.append(
            f'<g class="{pid}-fd"{delay(base + .3 + i * .12)}>'
            f'<circle cx="{f(cx)}" cy="{f(cy)}" r="15" fill="{P["bg"]}"/>'
            f'<g transform="translate({f(cx)} {f(cy)}) scale(.82)" fill="none" stroke="{P["light"]}" '
            f'stroke-opacity=".8" stroke-width="1.3" stroke-linecap="round" stroke-linejoin="round">'
            f'{hobby_icon(kind)}</g>'
            f'<text class="{pid}-m" x="{f(cx)}" y="{f(cy + 26)}" font-size="7" letter-spacing=".4" '
            f'text-anchor="middle" fill="{P["muted"]}">{esc(lab)}</text></g>')

    body = [bg, f'<g clip-path="url(#{pid}-clip)">{"".join(scene)}</g>',
            hud_corners(W, H, inset=10, size=16), card_border(W, H)]
    title = "Stack technique — carte des constellations"
    desc = " ; ".join(f"{g} : {', '.join(items)}" for g, items in cfg["groups"]) + \
        f". {oname} : " + ", ".join(lbl.lower() for _, lbl in hobbies) + "."
    return svg_doc(pid, W, H, title, desc, "", "".join(defs), "".join(body))


# ════════════════════════════════════════════════════════════════════════════
# Carte : télémétrie — jauges, langages, séries
# ════════════════════════════════════════════════════════════════════════════
def nice_max(v: float) -> int:
    """Graduation maximale « ronde » d'un instrument (≥ 115 % de la valeur)."""
    target, k = max(v * 1.15, 1), 1
    while True:
        for m in (1, 2, 5):
            if m * k >= target:
                return m * k
        k *= 10


def fmt_pct(x: float) -> str:
    return (f"{x:.1f}".replace(".", ",") if x < 10 else f"{x:.0f}") + "\u202f%"


def language_shares(data: dict, top: int) -> list[tuple[str, float]]:
    langs = data.get("languages") or []
    total = sum(l["size"] for l in langs) or 1
    head = [(l["name"], 100 * l["size"] / total) for l in langs[:top]]
    rest = 100 * sum(l["size"] for l in langs[top:]) / total
    return head + ([(CONFIG["telemetry"]["others"], rest)] if rest > 0.05 else [])


def render_telemetry(data: dict, stats: dict) -> str:
    pid, W, H = "tele", 840, 336
    cfg = CONFIG["telemetry"]
    rng = random.Random(CONFIG["seed"] + 3)
    frame_defs, bg = card_frame(pid, W, H)
    defs = [frame_defs, glow_filter(pid, std=2.5, strength=.5),
            f'<linearGradient id="{pid}-arc" x1="0" y1="1" x2="1" y2="0">'
            f'<stop offset="0" stop-color="{P["violet"]}"/><stop offset=".6" stop-color="{P["neon"]}"/>'
            f'<stop offset="1" stop-color="{P["light"]}"/></linearGradient>']
    css = []  # keyframes propres à chaque arc : l'état final est l'attribut, l'anim part de « vide »
    scene = [space_backdrop(rng, W, H, n=40, n_twinkle=5,
                            avoid=lambda x, y: 30 < x < 810 and 70 < y < 320)]

    def draw_from(start: float, d: float, dur: float = 1.6) -> str:
        name = f"{pid}-k{len(css)}"
        css.append(f"@keyframes {name}{{from{{stroke-dashoffset:{f(start)}}}}}"
                   f".{name}{{animation:{name} {dur}s cubic-bezier(.3,.7,.2,1) {d:.2f}s both}}")
        return name

    X0, X1 = 40, 800
    scene.append(f'<text class="{pid}-m {pid}-rv" x="{X0}" y="40" font-size="11" letter-spacing="3" '
                 f'fill="{P["text2"]}"><tspan fill="{P["neon"]}">//</tspan> {esc(cfg["title"])}</text>')
    scene.append(f'<text class="{pid}-m {pid}-rv"{delay(.1)} x="{X1}" y="40" font-size="10" letter-spacing="2" '
                 f'text-anchor="end" fill="{P["muted"]}">{esc(cfg["source"])}</text>')
    scene.append(hud_rule(pid, X0, X1, 56))
    scene.append(f'<text class="{pid}-m {pid}-rv"{delay(.15)} x="{X0}" y="86" font-size="9" letter-spacing="2.4" '
                 f'fill="{P["muted"]}">{esc(cfg["instruments"])}</text>')
    scene.append(f'<path class="{pid}-fd" d="M432 78V246" stroke="{P["border"]}" stroke-dasharray="2 4"/>')

    # ── Jauges d'instruments ──
    R, CY, A0, SPAN = 33, 158, 150, 240
    arc_len = R * math.radians(SPAN)
    p0, p1 = polar(0, 0, R, A0), polar(0, 0, R, A0 + SPAN)
    arc_d = f"M{f(p0[0])} {f(p0[1])}A{R} {R} 0 1 1 {f(p1[0])} {f(p1[1])}"
    for i, (key, label) in enumerate(cfg["gauges"]):
        cx = X0 + 46 + i * 96
        val = stats.get(key, 0)
        vmax = nice_max(val)
        frac = min(val / vmax, 1)
        d = .35 + i * .15
        ticks = "".join(
            "M{} {}L{} {}".format(*map(f, polar(0, 0, R + 5, A0 + SPAN * t / 10) + polar(0, 0, R + (9 if t % 5 == 0 else 7), A0 + SPAN * t / 10)))
            for t in range(11))
        ex, ey = polar(0, 0, R, A0 + SPAN * frac)
        lo, hi = polar(0, 0, R + 15, A0 - 4), polar(0, 0, R + 15, A0 + SPAN + 4)
        k = draw_from(arc_len, d)
        val_s = fmt_int(val)
        vs = 20 if len(val_s) <= 4 else 15
        scene.append(
            f'<g transform="translate({f(cx)} {CY})">'
            f'<g class="{pid}-fd"{delay(d - .2)}>'
            f'<path d="{arc_d}" fill="none" stroke="{P["border"]}" stroke-width="5" stroke-linecap="round"/>'
            f'<path d="{ticks}" stroke="{P["muted"]}" stroke-width=".8"/>'
            f'<text class="{pid}-m" x="{f(lo[0])}" y="{f(lo[1] + 3)}" font-size="7" text-anchor="middle" '
            f'fill="{P["muted"]}">0</text>'
            f'<text class="{pid}-m" x="{f(hi[0])}" y="{f(hi[1] + 3)}" font-size="7" text-anchor="middle" '
            f'fill="{P["muted"]}">{esc(fmt_int(vmax))}</text></g>'
            f'<path class="{k}" d="{arc_d}" fill="none" stroke="url(#{pid}-arc)" stroke-width="5" '
            f'stroke-linecap="round" stroke-dasharray="{f(arc_len)} {f(arc_len + 10)}" '
            f'stroke-dashoffset="{f(arc_len * (1 - frac))}" filter="url(#{pid}-glow)"/>'
            f'<circle class="{pid}-fd" cx="{f(ex)}" cy="{f(ey)}" r="2.2" fill="{P["text"]}"{delay(d + 1.4)}/>'
            f'<text class="{pid}-m {pid}-rv" x="0" y="{f(vs * .35)}" font-size="{vs}" font-weight="700" '
            f'text-anchor="middle" fill="{P["text"]}"{delay(d)}>{esc(val_s)}</text>'
            f'<text class="{pid}-m {pid}-rv" x="0" y="{R + 26}" font-size="8" letter-spacing="1.4" '
            f'text-anchor="middle" fill="{P["text2"]}"{delay(d)}>{esc(fit(label, 90, 8, mono=True, spacing=1.4))}</text>'
            f'</g>')

    # ── Anneaux orbitaux des langages ──
    shares = language_shares(data, cfg["top_languages"])
    tones = [(P["text"], 1), (P["light"], 1), (P["neon"], 1), (P["violet"], 1),
             (P["light"], .55), (P["neon"], .55), (P["violet"], .5), (P["muted"], 1)]
    if shares and shares[-1][0] == cfg["others"]:
        tones = tones[:len(shares) - 1] + [(P["muted"], 1)]
    RCX, RCY, R0, STEP = 548, 158, 86, 10.5
    rings = []
    for i, (name, pct) in enumerate(shares):
        r = R0 - i * STEP
        C = 2 * math.pi * r
        arc = C * pct / 100
        col, op = tones[i]
        d = .5 + i * .12
        k = draw_from(arc, d, 1.4)
        rings.append(
            f'<circle cx="{RCX}" cy="{RCY}" r="{f(r)}" fill="none" stroke="{P["border"]}" stroke-width="1"/>'
            f'<circle class="{k}" cx="{RCX}" cy="{RCY}" r="{f(r)}" fill="none" stroke="{col}" stroke-opacity="{op}" '
            f'stroke-width="4.5" stroke-dasharray="{f(arc)} {f(C)}" stroke-dashoffset="0" '
            f'transform="rotate(-90 {RCX} {RCY})"/>')
    r_in = R0 - len(shares) * STEP
    # satellite lent sur l'orbite extérieure
    rings.append(
        f'<circle cx="{RCX}" cy="{RCY}" r="{R0 + 8}" fill="none" stroke="{P["neon"]}" stroke-opacity=".3" '
        f'stroke-dasharray="1 6"/>'
        f'<circle r="2" fill="{P["light"]}"><animateMotion dur="40s" repeatCount="indefinite" '
        f'path="M{RCX} {RCY - R0 - 8}a{R0 + 8} {R0 + 8} 0 1 1 -.01 0"/></circle>')
    rings.append(
        f'<text class="{pid}-m" x="{RCX}" y="{RCY + 5}" font-size="15" font-weight="700" text-anchor="middle" '
        f'fill="{P["text"]}">{stats["languages"]}</text>'
        f'<text class="{pid}-m" x="{RCX}" y="{RCY + 15}" font-size="6" letter-spacing="1" text-anchor="middle" '
        f'fill="{P["muted"]}">LANG.</text>' if r_in > 14 else "")
    scene.append(f'<g class="{pid}-fd"{delay(.3)}>{"".join(rings)}</g>')

    # légende
    LX, LX1 = 660, 800
    scene.append(f'<text class="{pid}-m {pid}-rv"{delay(.15)} x="{LX}" y="86" font-size="9" letter-spacing="2.4" '
                 f'fill="{P["muted"]}">{esc(fit(cfg["languages"], LX1 - LX, 9, mono=True, spacing=2.4))}</text>')
    for i, (name, pct) in enumerate(shares):
        y = 110 + i * 21
        col, op = tones[i]
        pct_s = fmt_pct(pct)
        nm = fit(name, LX1 - LX - 20 - text_width(pct_s, 11, mono=True) - 8, 12.5)
        scene.append(
            f'<g class="{pid}-rv"{delay(.6 + i * .1)}>'
            f'<rect x="{LX}" y="{y - 6}" width="10" height="3" rx="1" fill="{col}" fill-opacity="{op}"/>'
            f'<text class="{pid}-s" x="{LX + 18}" y="{y}" font-size="12.5" fill="{P["text"]}">{esc(nm)}</text>'
            f'<text class="{pid}-m" x="{LX1}" y="{y}" font-size="11" text-anchor="end" fill="{P["text2"]}">'
            f'{esc(pct_s)}</text></g>')
    if not shares:
        scene.append(f'<text class="{pid}-m" x="{LX}" y="120" font-size="10" fill="{P["muted"]}">AUCUNE DONNÉE</text>')

    # ── Lectures de séries ──
    by, bh = 262, 52
    bw = X1 - X0
    scene.append(f'<g class="{pid}-rv"{delay(1.2)}><rect x="{X0}" y="{by}" width="{bw}" height="{bh}" rx="6" '
                 f'fill="{P["surface"]}" stroke="{P["border"]}"/>'
                 f'{hud_corners(bw, bh, inset=-3, size=8, x0=X0, y0=by, opacity=.55)}</g>')
    cw = bw / len(cfg["readouts"])
    for i, (key, label, unit1, unit_n) in enumerate(cfg["readouts"]):
        x = X0 + i * cw + 18
        val = stats.get(key, 0)
        val_s, unit = fmt_int(val), (unit1 if val <= 1 else unit_n)
        sep = f'<path d="M{f(X0 + i * cw)} {by + 12}V{by + bh - 12}" stroke="{P["border"]}"/>' if i else ""
        scene.append(
            f'<g class="{pid}-rv"{delay(1.35 + i * .15)}>{sep}'
            f'<text class="{pid}-m" x="{f(x)}" y="{by + 21}" font-size="8.5" letter-spacing="1.6" '
            f'fill="{P["muted"]}">{esc(fit(label, cw - 30, 8.5, mono=True, spacing=1.6))}</text>'
            f'<text class="{pid}-m" x="{f(x)}" y="{by + 42}" font-size="18" font-weight="700" fill="{P["text"]}">'
            f'{esc(val_s)}<tspan font-size="8.5" font-weight="400" letter-spacing="1" fill="{P["muted"]}" dx="6">'
            f'{esc(unit)}</tspan></text></g>')

    css.append("@media (prefers-reduced-motion: reduce){" + ",".join(f".{pid}-k{i}" for i in range(len(css))) +
               "{animation:none!important}}")
    body = [bg, f'<g clip-path="url(#{pid}-clip)">{"".join(scene)}</g>',
            hud_corners(W, H, inset=10, size=16), card_border(W, H)]
    title = "Télémétrie GitHub"
    desc = (f"{stats['contributions']} contributions sur 12 mois, {stats['repos']} dépôts publics, {stats['stars']} stars, "
            f"{stats['followers']} followers. Langages : " +
            ", ".join(f"{n} {p:.1f} %" for n, p in shares) +
            f". Série en cours : {stats['streak_current']} jours ; plus longue série : {stats['streak_longest']} jours ; "
            f"jours actifs : {stats['active_days']}.")
    return svg_doc(pid, W, H, title, desc, "".join(css), "".join(defs), "".join(body))


# ════════════════════════════════════════════════════════════════════════════
# Carte : starmap — calendrier des contributions en champ d'étoiles
# ════════════════════════════════════════════════════════════════════════════
def contribution_levels(counts: list[int]) -> list[int]:
    """Niveaux 0–4 par quartiles des jours actifs (comme GitHub, mais stable)."""
    active = sorted(c for c in counts if c > 0)
    if not active:
        return [0] * len(counts)
    q = [active[min(len(active) - 1, int(len(active) * r))] for r in (.25, .5, .75)]

    def lvl(c):
        if c <= 0:
            return 0
        return 1 + sum(c > t for t in q)
    return [lvl(c) for c in counts]


def render_starmap(data: dict, stats: dict) -> str:
    pid, W, H = "map", 840, 262
    cfg = CONFIG["starmap"]
    rng = random.Random(CONFIG["seed"] + 4)
    frame_defs, bg = card_frame(pid, W, H)
    defs = [frame_defs,
            f'<radialGradient id="{pid}-halo"><stop offset="0" stop-color="{P["light"]}" stop-opacity=".7"/>'
            f'<stop offset=".4" stop-color="{P["neon"]}" stop-opacity=".3"/>'
            f'<stop offset="1" stop-color="{P["neon"]}" stop-opacity="0"/></radialGradient>',
            f'<linearGradient id="{pid}-scan" x1="0" y1="0" x2="1" y2="0">'
            f'<stop offset="0" stop-color="{P["neon"]}" stop-opacity="0"/>'
            f'<stop offset="1" stop-color="{P["neon"]}" stop-opacity=".22"/></linearGradient>']
    scene = [space_backdrop(rng, W, H, n=30, n_twinkle=3, avoid=lambda x, y: 30 < x < 810 and 22 < y < 244)]

    X0, X1 = 40, 800
    scene.append(f'<text class="{pid}-m {pid}-rv" x="{X0}" y="40" font-size="11" letter-spacing="3" '
                 f'fill="{P["text2"]}"><tspan fill="{P["neon"]}">//</tspan> {esc(cfg["title"])}</text>')
    scene.append(f'<text class="{pid}-m {pid}-rv"{delay(.1)} x="{X1}" y="40" font-size="10" letter-spacing="2" '
                 f'text-anchor="end" fill="{P["muted"]}">{esc(cfg["hint"])}</text>')
    scene.append(hud_rule(pid, X0, X1, 56))

    cal = sorted(data.get("calendar") or [], key=lambda d: d["date"])
    days = [(dt.date.fromisoformat(d["date"]), d["count"]) for d in cal]
    GX0, GY0 = 76, 100
    if not days:
        scene.append(f'<text class="{pid}-m" x="{W / 2}" y="150" font-size="11" letter-spacing="2" '
                     f'text-anchor="middle" fill="{P["muted"]}">AUCUNE DONNÉE DE CONTRIBUTION</text>')
    else:
        first = days[0][0] - dt.timedelta(days=days[0][0].weekday())  # lundi de la 1re semaine
        n_cols = (days[-1][0] - first).days // 7 + 1
        cell = min(14.0, (X1 - GX0) / n_cols)
        levels = contribution_levels([c for _, c in days])

        def pos(day):
            col, row = (day - first).days // 7, day.weekday()
            return GX0 + col * cell + cell / 2, GY0 + row * cell + cell / 2, col

        # jours de la semaine
        for row, lab in cfg["days"].items():
            scene.append(f'<text class="{pid}-m {pid}-fd" x="{GX0 - 10}" y="{f(GY0 + row * cell + cell / 2 + 3)}" '
                         f'font-size="8" letter-spacing="1" text-anchor="end" fill="{P["muted"]}">{lab}</text>')
        # mois (au 1er lundi qui change de mois, sans se chevaucher)
        last_col, last_month = -9, None
        for c in range(n_cols):
            monday = first + dt.timedelta(days=7 * c)
            if monday.month != last_month and c - last_col >= 3:
                if c > 0 or monday.day <= 7:
                    scene.append(f'<text class="{pid}-m {pid}-fd" x="{f(GX0 + c * cell)}" y="{GY0 - 10}" font-size="8" '
                                 f'letter-spacing="1.2" fill="{P["muted"]}">{cfg["months"][monday.month - 1]}</text>')
                    last_col = c
            last_month = monday.month

        # étoiles, colonne par colonne
        style = {  # niveau → (rayon, couleur, opacité, halo)
            0: (.85, P["muted"], .55, 0), 1: (1.35, P["violet"], .85, 0), 2: (1.85, P["neon"], 1, 0),
            3: (2.35, P["light"], 1, 6), 4: (2.9, P["text"], 1, 8),
        }
        cols: dict[int, list[str]] = {}
        bright = []
        for (day, cnt), lv in zip(days, levels):
            x, y, col = pos(day)
            r, colr, op, halo = style[lv]
            if lv == 0:  # poussière d'étoiles : léger décalage seedé pour un rendu moins « grille »
                x, y = x + rng.uniform(-1.2, 1.2), y + rng.uniform(-1.2, 1.2)
                op = rng.uniform(.35, .6)
            el = ""
            if halo:
                el += f'<circle cx="{f(x)}" cy="{f(y)}" r="{halo}" fill="url(#{pid}-halo)"/>'
                bright.append((cnt, day, x, y))
            el += f'<circle cx="{f(x)}" cy="{f(y)}" r="{f(r)}" fill="{colr}"' + (f' opacity="{op}"' if op < 1 else "") + "/>"
            cols.setdefault(col, []).append(el)
        for col, els in sorted(cols.items()):
            scene.append(f'<g class="{pid}-fd" style="animation-delay:{.25 + col * .018:.2f}s">{"".join(els)}</g>')

        # constellation des jours les plus intenses (ordre chronologique)
        top = sorted(sorted(bright, key=lambda b: (-b[0], b[1]))[:12], key=lambda b: b[1])
        # on ne relie que des jours proches (≤ 6 semaines) pour garder un dessin de constellation
        for a, b in zip(top, top[1:]):
            L = math.hypot(b[2] - a[2], b[3] - a[3])
            if L <= 6 * cell:
                scene.append(f'<path class="{pid}-dr" d="M{f(a[2])} {f(a[3])}L{f(b[2])} {f(b[3])}" '
                             f'stroke="{P["light"]}" stroke-opacity=".35" stroke-dasharray="{f(L)}" '
                             f'stroke-dashoffset="{f(L)}" style="animation-delay:1.4s"/>')
        # scintillement des plus brillantes
        for _, _, x, y in top[:10]:
            scene.append(
                f'<circle cx="{f(x)}" cy="{f(y)}" r="9" fill="url(#{pid}-halo)" opacity="0">'
                f'<animate attributeName="opacity" values="0;.9;0" dur="{f(rng.uniform(3.5, 6))}s" '
                f'begin="{f(rng.uniform(2, 7))}s" repeatCount="indefinite"/></circle>')

        # ligne de scan : traverse la carte puis marque une pause
        gw, gh = n_cols * cell, 7 * cell
        defs.append(f'<clipPath id="{pid}-grid"><rect x="{GX0 - 4}" y="{GY0 - 4}" width="{f(gw + 8)}" '
                    f'height="{f(gh + 8)}"/></clipPath>')
        scene.append(
            f'<g clip-path="url(#{pid}-grid)"><g>'
            f'<rect x="-60" y="{GY0 - 4}" width="60" height="{f(gh + 8)}" fill="url(#{pid}-scan)"/>'
            f'<rect x="-1" y="{GY0 - 4}" width="1.2" height="{f(gh + 8)}" fill="{P["neon"]}" opacity=".8"/>'
            f'<animateTransform attributeName="transform" type="translate" values="{GX0 - 10} 0;{f(GX0 + gw + 70)} 0;'
            f'{f(GX0 + gw + 70)} 0" keyTimes="0;.72;1" dur="11s" begin="1.6s" repeatCount="indefinite"/></g></g>')

        # pied : période + légende
        y = GY0 + gh + 34
        m = cfg["months"]
        period = f"{m[days[0][0].month - 1]} {days[0][0].year} → {m[days[-1][0].month - 1]} {days[-1][0].year}"
        summary = f"{fmt_int(stats['contributions'])} CONTRIBUTIONS · {fmt_int(stats['active_days'])} JOURS ACTIFS · {period}"
        scene.append(f'<text class="{pid}-m {pid}-rv"{delay(1.2)} x="{GX0}" y="{f(y)}" font-size="9" letter-spacing="1.6" '
                     f'fill="{P["text2"]}">{esc(fit(summary, 470, 9, mono=True, spacing=1.6))}</text>')
        lx = X1 - 5 * 16 - text_width(cfg["more"], 8, mono=True, spacing=1.2) - 8
        leg = [f'<text class="{pid}-m" x="{f(lx - 8)}" y="{f(y)}" font-size="8" letter-spacing="1.2" text-anchor="end" '
               f'fill="{P["muted"]}">{esc(cfg["less"])}</text>']
        for lv in range(5):
            r, colr, op, halo = style[lv]
            cx = lx + 8 + lv * 16
            if halo:
                leg.append(f'<circle cx="{f(cx)}" cy="{f(y - 3)}" r="{halo * .8}" fill="url(#{pid}-halo)"/>')
            leg.append(f'<circle cx="{f(cx)}" cy="{f(y - 3)}" r="{f(r)}" fill="{colr}"'
                       + (f' opacity="{op}"' if op < 1 else "") + "/>")
        leg.append(f'<text class="{pid}-m" x="{f(lx + 5 * 16 + 6)}" y="{f(y)}" font-size="8" letter-spacing="1.2" '
                   f'fill="{P["muted"]}">{esc(cfg["more"])}</text>')
        scene.append(f'<g class="{pid}-rv"{delay(1.3)}>{"".join(leg)}</g>')

    body = [bg, f'<g clip-path="url(#{pid}-clip)">{"".join(scene)}</g>',
            hud_corners(W, H, inset=10, size=16), card_border(W, H)]
    title = "Carte stellaire des contributions GitHub sur 12 mois"
    desc = (f"Chaque jour des 12 derniers mois est une étoile, plus grande et plus brillante selon l'activité. "
            f"{stats['contributions']} contributions, {stats['active_days']} jours actifs.")
    return svg_doc(pid, W, H, title, desc, "", "".join(defs), "".join(body))


# ════════════════════════════════════════════════════════════════════════════
# Cartes : titres de section
# ════════════════════════════════════════════════════════════════════════════
def render_section(index: str, title: str, subtitle: str) -> str:
    pid, W, H = f"sec{index}", 840, 64
    frame_defs, bg = card_frame(pid, W, H, rx=12)
    defs = [frame_defs, title_gradient(pid)]
    X0, X1, Y = 40, 800, 40
    tw = text_width(title, 22, bold=True)
    sub = fit(subtitle, 300, 9, mono=True, spacing=2.4)
    sw = text_width(sub, 9, mono=True, spacing=2.4)
    lx0 = X0 + 34 + tw + 18 + sw + 16
    L = max(X1 - 44 - lx0, 0)
    scene = [
        f'<path class="{pid}-fd" d="M{X0 - 14} {Y + 4}V{Y - 18}H{X0 - 6}" fill="none" stroke="{P["neon"]}" stroke-width="1.4"/>',
        f'<text class="{pid}-m {pid}-rv" x="{X0}" y="{Y - 1}" font-size="11" letter-spacing="1.5" '
        f'fill="{P["neon"]}">{esc(index)}</text>',
        f'<text class="{pid}-s {pid}-rv"{delay(.1)} x="{X0 + 34}" y="{Y + 2}" font-size="22" font-weight="700" '
        f'fill="url(#{pid}-tg)">{esc(title)}</text>',
        f'<text class="{pid}-m {pid}-rv"{delay(.2)} x="{f(X0 + 34 + tw + 18)}" y="{Y - 1}" font-size="9" '
        f'letter-spacing="2.4" fill="{P["muted"]}">{esc(sub)}</text>',
    ]
    if L > 20:
        ticks = "".join(f"M{f(lx0 + L * i / 8)} {Y - 4}v{-5 if i in (0, 8) else -2.5}" for i in range(9))
        scene.append(f'<path class="{pid}-dr" d="M{f(lx0)} {Y - 4}H{f(lx0 + L)}" stroke="{P["violet"]}" '
                     f'stroke-opacity=".55" stroke-dasharray="{f(L)}" stroke-dashoffset="{f(L)}" style="animation-delay:.3s"/>'
                     f'<path class="{pid}-fd" d="{ticks}" stroke="{P["muted"]}" style="animation-delay:1s"/>')
    scene.append(f'<text class="{pid}-m {pid}-fd" x="{X1}" y="{Y - 1}" font-size="9" letter-spacing="2" text-anchor="end" '
                 f'fill="{P["muted"]}" style="animation-delay:1.1s">S-{esc(index)}</text>')
    body = [bg, "".join(scene), card_border(W, H, rx=12)]
    return svg_doc(pid, W, H, f"Section {index} — {title}", subtitle.capitalize(), "", "".join(defs), "".join(body))


# ════════════════════════════════════════════════════════════════════════════
# Carte : footer — fin de transmission
# ════════════════════════════════════════════════════════════════════════════
def render_footer(data: dict, stats: dict) -> str:
    pid, W, H = "foot", 840, 180
    cfg = CONFIG["footer"]
    rng = random.Random(CONFIG["seed"] + 5)
    frame_defs, bg = card_frame(pid, W, H)
    defs = [frame_defs]
    scene = [space_backdrop(rng, W, H, n=35, n_twinkle=5, avoid=lambda x, y: (30 < x < 640 and 28 < y < 100) or (280 < x < 560 and 116 < y < 176))]
    X0 = 40
    scene.append(
        f'<text class="{pid}-m {pid}-rv" x="{X0}" y="52" font-size="14"><tspan fill="{P["neon"]}">'
        f'{esc(CONFIG["prompt_path"])}</tspan><tspan fill="{P["muted"]}"> $ </tspan>'
        f'<tspan fill="{P["text"]}">{esc(cfg["command"])}</tspan></text>')

    # devise tapée une fois (SMIL, figée à la fin), curseur qui clignote ensuite
    fs, ty, tx = 16, 86, X0 + 20
    cw = MONO_EM * fs
    motto = fit(cfg["motto"], 800 - tx - 14, fs, mono=True)
    n = len(motto)
    step, start = .045, .9
    kt = ";".join(f"{k / n:.4f}" for k in range(n + 1))
    widths = ";".join(f(k * cw + (1 if k else 0)) for k in range(n + 1))
    xs = ";".join(f(tx + k * cw + 2) for k in range(n + 1))
    dur = f(n * step)
    defs.append(f'<clipPath id="{pid}-tw"><rect x="{tx}" y="{ty - fs}" width="0" height="{fs + 6}">'
                f'<animate attributeName="width" values="{widths}" keyTimes="{kt}" calcMode="discrete" '
                f'dur="{dur}s" begin="{start}s" fill="freeze"/></rect></clipPath>')
    text = (f'<text class="{pid}-m" x="{tx}" y="{ty}" font-size="{fs}" fill="{P["text"]}" '
            f'textLength="{f(n * cw)}" lengthAdjust="spacing"')
    cursor = (f'<rect x="{{x}}" y="{ty - fs + 2}" width="{f(cw * .8)}" height="{fs + 1}" fill="{P["neon"]}" opacity=".85">'
              '{{anim}}<animate attributeName="opacity" values=".85;.15" keyTimes="0;.55" calcMode="discrete" '
              'dur="1.1s" repeatCount="indefinite"/></rect>')
    live = (f'{text} clip-path="url(#{pid}-tw)">{esc(motto)}</text>' +
            cursor.replace("{x}", f(tx + 2)).replace(
                "{anim}", f'<animate attributeName="x" values="{xs}" keyTimes="{kt}" calcMode="discrete" '
                          f'dur="{dur}s" begin="{start}s" fill="freeze"/>'))
    still = f'{text}>{esc(motto)}</text>' + cursor.replace("{x}", f(tx + n * cw + 2)).replace("{anim}", "")
    scene.append(f'<g class="{pid}-rv"{delay(.3)}><text class="{pid}-m" x="{X0}" y="{ty}" font-size="{fs}" '
                 f'fill="{P["neon"]}">&gt;</text><g class="{pid}-live">{live}</g><g class="{pid}-still">{still}</g></g>')

    scene.append(hud_rule(pid, X0, 800, 114, ticks=8))

    # orbite de 4 points + fin de transmission
    ocx, ocy, rx, ry = W / 2, 136, 30, 7
    orbit = f"M{f(ocx - rx)} {ocy}a{rx} {ry} 0 1 0 {2 * rx} 0a{rx} {ry} 0 1 0 {-2 * rx} 0"
    dots = "".join(
        f'<circle r="{f(1.6 + .5 * (i == 0))}" fill="{P["light"] if i else P["text"]}" opacity="{f(1 - i * .18)}">'
        f'<animateMotion dur="9s" begin="-{f(i * 2.25)}s" repeatCount="indefinite" path="{orbit}"/></circle>'
        for i in range(4))
    scene.append(
        f'<g class="{pid}-fd" style="animation-delay:1.4s"><path d="{orbit}" fill="none" stroke="{P["violet"]}" '
        f'stroke-opacity=".35"/><circle cx="{f(ocx)}" cy="{ocy}" r="2.4" fill="{P["neon"]}"/>{dots}</g>')
    scene.append(f'<text class="{pid}-m {pid}-fd" x="{f(ocx)}" y="{H - 18}" font-size="10" letter-spacing="3" '
                 f'text-anchor="middle" fill="{P["text2"]}" style="animation-delay:1.6s">{esc(cfg["end"])}</text>')

    body = [bg, f'<g clip-path="url(#{pid}-clip)">{"".join(scene)}</g>',
            hud_corners(W, H, inset=10, size=16), card_border(W, H)]
    return svg_doc(pid, W, H, "Fin de transmission", f"Devise : {cfg['motto']}.", "", "".join(defs), "".join(body))


# ════════════════════════════════════════════════════════════════════════════
# Cartes demi-largeur : fiches mission et canaux de contact
# ════════════════════════════════════════════════════════════════════════════
def sheen(pid: str, W: int, H: int, period: float = 8, begin: float = 2.5) -> tuple[str, str]:
    """Reflet lumineux discret qui traverse la carte puis marque une longue pause."""
    d = (f'<linearGradient id="{pid}-sheen" x1="0" y1="0" x2="1" y2="0">'
         f'<stop offset="0" stop-color="{P["light"]}" stop-opacity="0"/>'
         f'<stop offset=".5" stop-color="{P["light"]}" stop-opacity=".07"/>'
         f'<stop offset="1" stop-color="{P["light"]}" stop-opacity="0"/></linearGradient>')
    b = (f'<rect x="-120" y="-40" width="90" height="{H + 80}" fill="url(#{pid}-sheen)" transform="skewX(-18)">'
         f'<animateTransform attributeName="transform" type="translate" values="0 0;{W + 220} 0;{W + 220} 0" '
         f'keyTimes="0;.3;1" dur="{period}s" begin="{begin}s" repeatCount="indefinite" additive="sum"/></rect>')
    return d, b


def short_url(url: str) -> str:
    return url.split("://", 1)[-1].rstrip("/")


def arrow_glyph(x: float, y: float, color: str, animated: bool = True) -> str:
    """Flèche dessinée (pas de glyphe) qui avance et revient doucement."""
    a = (f'<path d="M0 0H13M8-4.5L13 0L8 4.5" fill="none" stroke="{color}" stroke-width="1.6" '
         f'stroke-linecap="round" stroke-linejoin="round"/>')
    anim = ('<animateTransform attributeName="transform" type="translate" additive="sum" values="0 0;4 0;0 0" '
            'keyTimes="0;.5;1" dur="2.2s" repeatCount="indefinite" calcMode="spline" '
            'keySplines=".4 0 .2 1;.4 0 .2 1"/>' if animated else "")
    return f'<g transform="translate({f(x)} {f(y)})"><g>{a}{anim}</g></g>'


def render_mission(index: int, proj: dict) -> str:
    pid, W, H = f"m{index:02d}", 410, 220
    rng = random.Random(CONFIG["seed"] + 10 + index)
    frame_defs, bg = card_frame(pid, W, H, rx=14)
    sd, sb = sheen(pid, W, H, begin=2.5 + index * 1.3)
    defs = [frame_defs, title_gradient(pid), sd]
    X0, X1 = 24, W - 24
    tw = X1 - X0
    scene = [space_backdrop(rng, W, H, n=16, n_twinkle=3, avoid=lambda x, y: 16 < x < W - 16 and 20 < y < H - 16)]

    # en-tête : identifiant + statut
    status = proj.get("status", "")
    sw = text_width(status, 8.5, mono=True, spacing=1.6)
    scene.append(
        f'<text class="{pid}-m {pid}-rv" x="{X0}" y="34" font-size="10" letter-spacing="3" fill="{P["neon"]}">'
        f'MISSION {index:02d}</text>'
        f'<g class="{pid}-rv"{delay(.1)}><circle cx="{f(X1 - sw - 8)}" cy="30.8" r="2.6" fill="{P["neon"]}">'
        f'<animate attributeName="opacity" values="1;.4;1" dur="3.2s" repeatCount="indefinite"/></circle>'
        f'<text class="{pid}-m" x="{X1}" y="34" font-size="8.5" letter-spacing="1.6" text-anchor="end" '
        f'fill="{P["text2"]}">{esc(status)}</text></g>')
    scene.append(hud_rule(pid, X0, X1, 46, ticks=6))

    name = fit(proj["name"], tw, 21, bold=True)
    scene.append(f'<text class="{pid}-s {pid}-rv"{delay(.2)} x="{X0}" y="78" font-size="21" font-weight="700" '
                 f'fill="url(#{pid}-tg)">{esc(name)}</text>')

    # description : 2 lignes max
    lines = wrap_rich(proj["description"], tw, 12.5)
    if len(lines) > 2:
        last = _join(lines[1] + [t for l in lines[2:] for t in l])
        lines = [lines[0], [(fit(last, tw, 12.5), False, False)]]
    for i, line in enumerate(lines):
        scene.append(f'<text class="{pid}-s {pid}-rv"{delay(.3 + i * .08)} x="{X0}" y="{102 + i * 18}" '
                     f'font-size="12.5" fill="{P["text2"]}">{esc(_join(line))}</text>')

    # stack
    stack = fit("  ·  ".join(proj.get("stack", [])), tw, 10.5, mono=True)
    scene.append(f'<text class="{pid}-m {pid}-rv"{delay(.45)} x="{X0}" y="150" font-size="10.5" '
                 f'fill="{P["light"]}">{esc(stack)}</text>')

    # tags : étiquettes rectangulaires à coins coupés
    tx = X0
    tags = []
    for tag in proj.get("tags", []):
        w = text_width(tag, 8, mono=True, spacing=1.4) + 14
        if tx + w > X1:
            break
        c = 3
        tags.append(f'<path d="M{f(tx + c)} 160H{f(tx + w)}V{f(176 - c)}L{f(tx + w - c)} 176H{f(tx)}V{f(160 + c)}Z" '
                    f'fill="{P["deep"]}" fill-opacity=".35" stroke="{P["violet"]}" stroke-opacity=".55"/>'
                    f'<text class="{pid}-m" x="{f(tx + 7)}" y="171" font-size="8" letter-spacing="1.4" '
                    f'fill="{P["light"]}">{esc(tag)}</text>')
        tx += w + 6
    scene.append(f'<g class="{pid}-rv"{delay(.55)}>{"".join(tags)}</g>')

    # pied : lien + flèche
    url = fit(proj.get("display_url") or short_url(proj["url"]), tw - 30, 9, mono=True)
    scene.append(f'<g class="{pid}-rv"{delay(.65)}><path d="M{X0} 188H{X1}" stroke="{P["border"]}"/>'
                 f'<text class="{pid}-m" x="{X0}" y="206" font-size="9" letter-spacing=".6" fill="{P["muted"]}">'
                 f'{esc(url)}</text>{arrow_glyph(X1 - 14, 202.5, P["neon"])}</g>')

    body = [bg, f'<g clip-path="url(#{pid}-clip)">{"".join(scene)}{sb}</g>',
            hud_corners(W, H, inset=8, size=12), card_border(W, H, rx=14)]
    desc = (f"{proj['description']} Stack : {', '.join(proj.get('stack', []))}. "
            f"Statut : {status.lower()}. Lien : {short_url(proj['url'])}.")
    return svg_doc(pid, W, H, f"Mission {index:02d} — {proj['name']}", desc, "", "".join(defs), "".join(body))


def contact_icon(kind: str) -> str:
    if kind == "mail":
        return '<rect x="-11" y="-8" width="22" height="16" rx="2.5"/><path d="M-10-6.5L0 1.5L10-6.5"/>'
    if kind == "profile":
        return ('<rect x="-11" y="-9" width="22" height="18" rx="3"/><circle cx="-4" cy="-1.5" r="3"/>'
                '<path d="M-9 6Q-4 1.5 1 6M4-3H8M4 1H8"/>')
    return '<circle r="8"/>'


def render_contact(index: int, c: dict) -> str:
    pid, W, H = f"c{index:02d}", 410, 112
    rng = random.Random(CONFIG["seed"] + 20 + index)
    frame_defs, bg = card_frame(pid, W, H, rx=14)
    sd, sb = sheen(pid, W, H, period=9, begin=3 + index * 1.5)
    defs = [frame_defs, sd]
    scene = [space_backdrop(rng, W, H, n=12, n_twinkle=2, avoid=lambda x, y: 16 < x < W - 16 and 16 < y < H - 16)]
    IX, IY = 46, 56
    scene.append(
        f'<g class="{pid}-rv"><circle cx="{IX}" cy="{IY}" r="24" fill="{P["surface"]}" stroke="{P["border"]}"/>'
        f'<circle cx="{IX}" cy="{IY}" r="28" fill="none" stroke="{P["neon"]}" stroke-opacity=".45" stroke-dasharray="2 5">'
        f'<animateTransform attributeName="transform" type="rotate" from="0 {IX} {IY}" to="360 {IX} {IY}" dur="40s" '
        f'repeatCount="indefinite"/></circle>'
        f'<g transform="translate({IX} {IY})" fill="none" stroke="{P["light"]}" stroke-width="1.5" '
        f'stroke-linecap="round" stroke-linejoin="round">{contact_icon(c["icon"])}</g></g>')
    X, X1 = 88, W - 52
    tw = X1 - X
    scene.append(
        f'<text class="{pid}-m {pid}-rv"{delay(.1)} x="{X}" y="40" font-size="8.5" letter-spacing="2" '
        f'fill="{P["muted"]}">{esc(fit(c["channel"], tw, 8.5, mono=True, spacing=2))}</text>'
        f'<text class="{pid}-m {pid}-rv"{delay(.2)} x="{X}" y="63" font-size="13" font-weight="600" '
        f'fill="{P["text"]}">{esc(fit(c["value"], tw, 13, mono=True))}</text>'
        f'<text class="{pid}-s {pid}-rv"{delay(.3)} x="{X}" y="83" font-size="11.5" fill="{P["text2"]}">'
        f'{esc(fit(c["hint"], tw, 11.5))}</text>')
    scene.append(f'<g class="{pid}-rv"{delay(.4)}><circle cx="{W - 32}" cy="{IY}" r="14" fill="none" '
                 f'stroke="{P["neon"]}" stroke-opacity=".5"/>{arrow_glyph(W - 38.5, IY, P["neon"])}</g>')
    body = [bg, f'<g clip-path="url(#{pid}-clip)">{"".join(scene)}{sb}</g>',
            hud_corners(W, H, inset=8, size=12), card_border(W, H, rx=14)]
    return svg_doc(pid, W, H, f"Contact — {c['channel'].split('·')[-1].strip().capitalize()}",
                   f"{c['value']}. {c['hint']}.", "", "".join(defs), "".join(body))


# ════════════════════════════════════════════════════════════════════════════
# Point d'entrée
# ════════════════════════════════════════════════════════════════════════════
CARDS = {
    "hero.svg": render_hero,
    "about.svg": render_about,
    "stack.svg": render_stack,
    "telemetry.svg": render_telemetry,
    "starmap.svg": render_starmap,
    "footer.svg": render_footer,
}


def main() -> int:
    data = load_data()
    stats = compute_stats(data)
    print("· génération des visuels :")
    for name, render in CARDS.items():
        write_svg(name, render(data, stats))
    for slug, index, title, subtitle in CONFIG["sections"]:
        write_svg(f"section-{slug}.svg", render_section(index, title, subtitle))
    for i, proj in enumerate(CONFIG["projects"], 1):
        write_svg(proj["file"], render_mission(i, proj))
    for i, contact in enumerate(CONFIG["contacts"], 1):
        write_svg(contact["file"], render_contact(i, contact))
    return 0


if __name__ == "__main__":
    sys.exit(main())
