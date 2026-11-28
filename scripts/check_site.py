#!/usr/bin/env python3
"""Controleert de statische OiCoi OyKoy-landingspagina."""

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
require(ROOT / "assets" / "globe.jpg")

html_path = ROOT / "index.html"
html = html_path.read_text(encoding="utf-8") if html_path.is_file() else ""

cname_path = ROOT / "CNAME"
if cname_path.is_file():
    cname = cname_path.read_text(encoding="utf-8").strip()
    if not cname or any(ch.isspace() for ch in cname) or "." not in cname:
        errors.append(f"CNAME is geen domeinnaam: {cname!r}")

globe_path = ROOT / "assets" / "globe.jpg"
if globe_path.is_file():
    globe = globe_path.read_bytes()
    if not globe.startswith(b"\xff\xd8\xff"):
        errors.append("assets/globe.jpg is geen JPEG")
    if len(globe) < 10_000:
        errors.append("assets/globe.jpg is verdacht klein")

if html:
    title = re.search(r"<title>(.*?)</title>", html, flags=re.DOTALL)
    title_text = title.group(1).strip() if title else ""
    if "OiCoi OyKoy" not in title_text:
        errors.append(f"<title> bevat het merk niet: {title_text!r}")
    if "Single Page App" in title_text:
        errors.append("<title> is nog de generieke tekst Single Page App")

    forbidden = (
        ("Oicoi.com", "Verouderde merknaam Oicoi.com staat nog in de pagina"),
        ("OicOi", "Verouderde spelling OicOi staat nog in de pagina"),
        ("wikimedia.org", "De pagina linkt nog naar Wikimedia"),
        ('href="#actie"', "Lege anchor #actie bestaat nog"),
        ('href="#info"', "Lege anchor #info bestaat nog"),
    )
    for needle, message in forbidden:
        if needle in html:
            errors.append(message)

    required = (
        ("assets/globe.jpg", "Splash gebruikt niet de lokale wereldbol"),
        ('id="modal-actie"', "Venster Aan de slag ontbreekt"),
        ('id="modal-info"', "Venster Meer informatie ontbreekt"),
        ("openModal('modal-actie')", "Knop Aan de slag opent geen venster"),
        ("openModal('modal-info')", "Knop Meer informatie opent geen venster"),
        ('id="home"', "Home-link heeft geen doel"),
        ("go4Earth = ", "Splash mist de go4Earth-regel"),
        ("OiCoi OyKoy", "Merknaam OiCoi OyKoy ontbreekt"),
        ("info@myfreemium.app", "Contactadres ontbreekt in Aan de slag"),
        ("https://b-t-w.top", "Voorbeeldenlink ontbreekt"),
    )
    for needle, message in required:
        if needle not in html:
            errors.append(message)

    if html.count("OiCoi OyKoy") < 4:
        errors.append("Merknaam OiCoi OyKoy is niet doorgevoerd in splash, header en vensters")

license_path = ROOT / "LICENSE"
if license_path.is_file():
    license_text = license_path.read_text(encoding="utf-8")
    if "OiCoi OyKoy" not in license_text:
        errors.append("LICENSE noemt de rechthebbende niet")
    if "Natural Earth" not in license_text:
        errors.append("LICENSE vermeldt de publiek-domeinbron van de wereldbol niet")

if errors:
    print("Mislukt:")
    for err in errors:
        print(f" - {err}")
    sys.exit(1)

print("OK: sitebestanden, merknaam, knoppen, lokale wereldbol en licentie.")
