#!/usr/bin/env python3
"""Controleert de OiCoi OyKoy marketing-site."""

import re
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
errors = []


def require(path: Path) -> None:
    if not path.is_file():
        errors.append(f"Ontbreekt: {path.relative_to(ROOT)}")


require(ROOT / "index.html")
require(ROOT / "CNAME")
require(ROOT / "LICENSE")
require(ROOT / "README.md")

html = (ROOT / "index.html").read_text(encoding="utf-8")

cname = (ROOT / "CNAME").read_text(encoding="utf-8").strip()
if not cname or any(ch.isspace() for ch in cname) or "." not in cname:
    errors.append(f"CNAME is geen domeinnaam: {cname!r}")

if re.search(r"\bn8n\b", html, re.IGNORECASE):
    errors.append("De pagina mag het merkwoord n8n niet gebruiken")

forbidden = ("Single Page App", "Oicoi.com", "wikimedia.org")
for needle in forbidden:
    if needle in html:
        errors.append(f"Verboden fragment in HTML: {needle!r}")

required_phrases = (
    ("OiCoi OyKoy", "Merknaam ontbreekt"),
    ("HTML", "HTML-dienst ontbreekt"),
    ("Gutenberg", "Gutenberg ontbreekt"),
    ("Elementor", "Elementor ontbreekt"),
    ("Crocoblock", "Crocoblock ontbreekt"),
    ("€6", "Prijs €6 ontbreekt"),
    ("€12", "Prijs €12 ontbreekt"),
    ("automation-hub", "Automation-hub (hosting zonder n8n-term) ontbreekt"),
    ("workflow", "Workflow/hosting-uitleg ontbreekt"),
    ("info@myfreemium.app", "Contactmail ontbreekt"),
    ('id="live"', "Sectie HTML live ontbreekt"),
    ('id="ombouw"', "Sectie ombouw ontbreekt"),
)
for needle, message in required_phrases:
    if needle not in html:
        errors.append(message)

if html.count("OiCoi OyKoy") < 3:
    errors.append("Merknaam komt te weinig voor")

license_text = (ROOT / "LICENSE").read_text(encoding="utf-8")
if "OiCoi OyKoy" not in license_text:
    errors.append("LICENSE noemt OiCoi OyKoy niet")

if errors:
    print("Mislukt:")
    for err in errors:
        print(f" - {err}")
    sys.exit(1)

print("OK: marketing-site, diensten, prijzen en merkcontrole.")
