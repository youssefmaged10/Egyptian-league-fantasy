from pathlib import Path
from typing import Dict, Any

BASE_DIR = Path(__file__).resolve().parent.parent
LOGOS_DIR = BASE_DIR / "static" / "assets" / "logos"
KITS_DIR = BASE_DIR / "static" / "assets" / "kits"


def render_club_logo_svg(club: Dict[str, Any]) -> str:
    cid = club["id"]
    p = club["primary_color"]
    s = club["secondary_color"]
    a = club["accent_color"]
    short = club["short_en"]

    # Custom emblem accents per iconic club
    emblem = ""
    if cid == "alahly":
        emblem = f"""
        <path d="M50 18 L54 27 L64 27 L56 33 L59 42 L50 36 L41 42 L44 33 L36 27 L46 27 Z" fill="{s}"/>
        <circle cx="34" cy="24" r="3" fill="{s}"/><circle cx="50" cy="14" r="3.5" fill="{s}"/><circle cx="66" cy="24" r="3" fill="{s}"/>
        <text x="50" y="66" text-anchor="middle" font-family="Inter,Arial,sans-serif" font-weight="900" font-size="18" fill="#FFFFFF" letter-spacing="1">AHLY</text>
        <text x="50" y="79" text-anchor="middle" font-family="Inter,Arial,sans-serif" font-weight="700" font-size="8.5" fill="{s}">1907</text>
        """
    elif cid == "zamalek":
        emblem = f"""
        <circle cx="50" cy="50" r="36" fill="#FFFFFF" stroke="{s}" stroke-width="5"/>
        <rect x="16" y="40" width="68" height="7" fill="{s}"/>
        <rect x="16" y="53" width="68" height="7" fill="{s}"/>
        <polygon points="50,22 57,36 43,36" fill="#0F172A"/>
        <text x="50" y="76" text-anchor="middle" font-family="Inter,Arial,sans-serif" font-weight="900" font-size="13" fill="#0F172A">ZSC</text>
        """
        return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="100" height="100">
          {emblem}
        </svg>"""
    elif cid == "pyramids":
        emblem = f"""
        <polygon points="50,22 76,66 24,66" fill="{s}" opacity="0.95"/>
        <polygon points="50,22 76,66 54,66" fill="#FFFFFF" opacity="0.28"/>
        <polygon points="34,48 50,66 18,66" fill="#38BDF8" opacity="0.7"/>
        <text x="50" y="81" text-anchor="middle" font-family="Inter,Arial,sans-serif" font-weight="900" font-size="11.5" fill="#FFFFFF" letter-spacing="1.2">PYRAMIDS</text>
        """
    else:
        emblem = f"""
        <path d="M22 44 L78 44" stroke="{s}" stroke-width="2.5" opacity="0.65"/>
        <circle cx="50" cy="33" r="9" fill="{s}" opacity="0.9"/>
        <path d="M46 33 L50 28 L54 33 L50 38 Z" fill="{p}"/>
        <text x="50" y="64" text-anchor="middle" font-family="Inter,Arial,sans-serif" font-weight="900" font-size="19" fill="{club['text_on_primary']}" letter-spacing="1">{short}</text>
        <text x="50" y="78" text-anchor="middle" font-family="Inter,Arial,sans-serif" font-weight="700" font-size="7.5" fill="{s}">EPL 26/27</text>
        """

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 100 100" width="100" height="100">
      <defs>
        <linearGradient id="g_{cid}" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="{p}"/>
          <stop offset="100%" stop-color="{a}"/>
        </linearGradient>
      </defs>
      <path d="M16 14 L84 14 L84 54 C84 74 50 90 50 90 C50 90 16 74 16 54 Z" fill="url(#g_{cid})" stroke="{s}" stroke-width="4" stroke-linejoin="round"/>
      <path d="M21 19 L79 19 L79 53 C79 69 50 83 50 83 C50 83 21 69 21 53 Z" fill="none" stroke="#FFFFFF" stroke-opacity="0.22" stroke-width="1.5"/>
      {emblem}
    </svg>"""


def _kit_pattern_layer(pattern: str, p: str, s: str, a: str, uid: str) -> str:
    if pattern == "ahly_2627":
        # 2026/27 Al Ahly Adidas: subtle tonal vertical stripes + black shoulder stripes + black cuffs/collar
        return f"""
        <g opacity="0.18">
          <rect x="44" y="24" width="6" height="84" fill="#000000"/>
          <rect x="57" y="24" width="6" height="84" fill="#000000"/>
          <rect x="70" y="24" width="6" height="84" fill="#000000"/>
        </g>
        <path d="M29 27 L42 20 M27 31 L42 23 M25 35 L42 26" stroke="#111827" stroke-width="2.4" stroke-linecap="round"/>
        <path d="M91 27 L78 20 M93 31 L78 23 M95 35 L78 26" stroke="#111827" stroke-width="2.4" stroke-linecap="round"/>
        <path d="M14 50 L27 56 L30 51 L17 45 Z" fill="#111827"/>
        <path d="M106 50 L93 56 L90 51 L103 45 Z" fill="#111827"/>
        """
    if pattern == "zamalek_2627":
        # 2026/27 Zamalek Nike: white base, double stepped red chest bands, red/black side panels
        return f"""
        <rect x="33" y="49" width="54" height="6" fill="#DC2626"/>
        <rect x="33" y="58" width="54" height="6" fill="#DC2626"/>
        <rect x="36" y="49" width="5" height="6" fill="#B91C1C"/>
        <rect x="79" y="58" width="5" height="6" fill="#B91C1C"/>
        <path d="M31 48 L35 48 L35 106 L31 106 Z" fill="#111827"/>
        <path d="M85 48 L89 48 L89 106 L85 106 Z" fill="#111827"/>
        """
    if pattern == "pyramids_2627":
        # 2026/27 Pyramids Puma: sky blue geometric pyramid chevrons
        return f"""
        <polygon points="60,34 86,78 34,78" fill="{s}" opacity="0.32"/>
        <polygon points="60,46 80,82 40,82" fill="#FFFFFF" opacity="0.18"/>
        <polygon points="60,58 76,90 44,90" fill="{s}" opacity="0.25"/>
        """
    if pattern == "stripes":
        return f"""
        <g opacity="0.88">
          <rect x="38" y="22" width="8" height="86" fill="{s}"/>
          <rect x="56" y="22" width="8" height="86" fill="{s}"/>
          <rect x="74" y="22" width="8" height="86" fill="{s}"/>
        </g>
        """
    if pattern == "sash":
        return f"""
        <polygon points="34,24 48,20 89,98 76,106" fill="{s}" opacity="0.88"/>
        <polygon points="48,20 53,20 91,92 89,98" fill="{a}" opacity="0.55"/>
        """
    if pattern == "hoops":
        return f"""
        <rect x="31" y="44" width="58" height="9" fill="{s}" opacity="0.82"/>
        <rect x="31" y="64" width="58" height="9" fill="{s}" opacity="0.82"/>
        <rect x="31" y="84" width="58" height="9" fill="{s}" opacity="0.72"/>
        """
    if pattern == "chevron":
        return f"""
        <polygon points="32,42 60,64 88,42 88,53 60,75 32,53" fill="{s}" opacity="0.9"/>
        """
    if pattern == "chest_band":
        return f"""
        <rect x="31" y="48" width="58" height="14" fill="{s}" opacity="0.92"/>
        <rect x="31" y="62" width="58" height="3" fill="#FFFFFF" opacity="0.7"/>
        """
    if pattern == "raglan":
        return f"""
        <path d="M31 24 L43 20 L34 55 L14 50 L22 28 Z" fill="{s}"/>
        <path d="M89 24 L77 20 L86 55 L106 50 L98 28 Z" fill="{s}"/>
        """
    # tonal_wave / default sleek modern gradient
    return f"""
    <path d="M32 52 Q60 40 88 52 L88 64 Q60 52 32 64 Z" fill="{s}" opacity="0.28"/>
    <path d="M32 72 Q60 60 88 72 L88 82 Q60 70 32 82 Z" fill="{s}" opacity="0.18"/>
    """


def render_kit_svg(club: Dict[str, Any], is_gk: bool = False) -> str:
    cid = club["id"]
    if is_gk:
        p = club["gk_primary"]
        s = club["gk_secondary"]
        a = club["primary_color"]
        pattern = "tonal_wave"
        collar_color = s
        uid = f"{cid}_gk"
    else:
        p = club["primary_color"]
        s = club["secondary_color"]
        a = club["accent_color"]
        pattern = club["kit_pattern"]
        collar_color = "#111827" if cid == "alahly" else s
        uid = f"{cid}_home"

    pattern_svg = _kit_pattern_layer(pattern, p, s, a, uid)
    crest_fill = s if p != s else "#0F172A"
    brand = club["kit_manufacturer"][:1].upper()

    return f"""<svg xmlns="http://www.w3.org/2000/svg" viewBox="0 0 120 120" width="120" height="120">
      <defs>
        <clipPath id="jersey_{uid}">
          <path d="M41 18 C48 25 72 25 79 18 L94 23 L108 48 L92 56 L87 46 L87 104 C87 106 85 108 83 108 L37 108 C35 108 33 106 33 104 L33 46 L28 56 L12 48 L26 23 Z"/>
        </clipPath>
        <linearGradient id="shade_{uid}" x1="0" y1="0" x2="1" y2="1">
          <stop offset="0%" stop-color="#FFFFFF" stop-opacity="0.14"/>
          <stop offset="55%" stop-color="#000000" stop-opacity="0"/>
          <stop offset="100%" stop-color="#000000" stop-opacity="0.24"/>
        </linearGradient>
      </defs>

      <!-- Drop shadow -->
      <ellipse cx="60" cy="112" rx="30" ry="4" fill="#000000" opacity="0.35"/>

      <!-- Jersey body -->
      <g clip-path="url(#jersey_{uid})">
        <rect x="10" y="14" width="100" height="98" fill="{p}"/>
        {pattern_svg}
        <rect x="10" y="14" width="100" height="98" fill="url(#shade_{uid})"/>
      </g>

      <!-- Outline -->
      <path d="M41 18 C48 25 72 25 79 18 L94 23 L108 48 L92 56 L87 46 L87 104 C87 106 85 108 83 108 L37 108 C35 108 33 106 33 104 L33 46 L28 56 L12 48 L26 23 Z"
            fill="none" stroke="rgba(255,255,255,0.22)" stroke-width="1.6" stroke-linejoin="round"/>

      <!-- Collar -->
      <path d="M41 18 C48 27 72 27 79 18 L75 15 C68 21 52 21 45 15 Z" fill="{collar_color}"/>
      <path d="M45 15 C52 20 68 20 75 15 C70 22 50 22 45 15 Z" fill="#090D0C" opacity="0.75"/>

      <!-- Sleeve cuffs -->
      <path d="M12 48 L28 56 L29.5 52.5 L14 44.5 Z" fill="{collar_color}" opacity="0.9"/>
      <path d="M108 48 L92 56 L90.5 52.5 L106 44.5 Z" fill="{collar_color}" opacity="0.9"/>

      <!-- Club crest & manufacturer mark on chest -->
      <path d="M68 35 L76 35 L76 41 C76 45 72 47 72 47 C72 47 68 45 68 41 Z" fill="{crest_fill}" stroke="#FFFFFF" stroke-width="0.9"/>
      <text x="46" y="43" text-anchor="middle" font-family="Inter,Arial,sans-serif" font-weight="900" font-size="7" fill="{club['text_on_primary'] if not is_gk else '#FFFFFF'}" opacity="0.88">{brand}</text>

      <!-- Subtle sponsor bar -->
      <rect x="44" y="64" width="32" height="5" rx="2.5" fill="#FFFFFF" opacity="0.18"/>
    </svg>"""


def generate_all_assets(clubs: list[Dict[str, Any]]) -> None:
    LOGOS_DIR.mkdir(parents=True, exist_ok=True)
    KITS_DIR.mkdir(parents=True, exist_ok=True)

    for club in clubs:
        cid = club["id"]
        (LOGOS_DIR / f"{cid}.svg").write_text(render_club_logo_svg(club), encoding="utf-8")
        (KITS_DIR / f"{cid}_home.svg").write_text(render_kit_svg(club, is_gk=False), encoding="utf-8")
        (KITS_DIR / f"{cid}_gk.svg").write_text(render_kit_svg(club, is_gk=True), encoding="utf-8")
