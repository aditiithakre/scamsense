import json
import re
from pathlib import Path

import tldextract
from rapidfuzz import fuzz

# Use the domain-ending list bundled with tldextract, so it works offline and starts fast.
extract = tldextract.TLDExtract(suffix_list_urls=())

BRANDS = json.loads((Path(__file__).parent.parent / "data" / "brands.json").read_text())

URL_PATTERN = re.compile(r"(?:https?://)?(?:www\.)?[a-z0-9][a-z0-9.-]*\.[a-z]{2,}(?:/\S*)?", re.IGNORECASE)
IP_URL_PATTERN = re.compile(r"https?://(\d{1,3}(?:\.\d{1,3}){3})")

SHORTENERS = {"bit.ly", "tinyurl.com", "t.co", "goo.gl", "is.gd", "cutt.ly", "rb.gy", "shorturl.at", "t.ly"}
RISKY_ENDINGS = {"xyz", "top", "club", "online", "site", "icu", "buzz", "live", "shop", "click", "link", "work", "rest", "fit"}


def _finding(rule: str, description: str, matched_text: str, weight: int) -> dict:
    return {"rule": rule, "description": description, "matched_text": matched_text, "weight": weight}


def find_links(message: str) -> list[str]:
    """Find everything in the message that looks like a web address."""
    return [m.rstrip(".,;:!?)\"'") for m in URL_PATTERN.findall(message)]


def _check_domain(ext) -> list[dict]:
    """Run all the checks on one website address."""
    registered = f"{ext.domain}.{ext.suffix}".lower()            # e.g. example.com
    full_host = ".".join(p for p in [ext.subdomain, ext.domain, ext.suffix] if p).lower()
    found = []

    if registered in SHORTENERS:
        found.append(_finding("link_shortener", "Uses a link shortener that hides the real website", full_host, 2))
    if ext.suffix.lower() in RISKY_ENDINGS:
        found.append(_finding("risky_ending", f"Website ending '.{ext.suffix}' is often used by scammers", full_host, 1))

    # 1. Is it an official website? Then it's a good sign, and we stop here.
    for brand in BRANDS:
        if registered in brand["domains"]:
            found.append(_finding("official_domain", f"Link goes to an official {brand['brand']} website", full_host, -2))
            return found

    # 2. Does it use a brand's name without being that brand's website?
    name_part = f"{ext.subdomain}.{ext.domain}".lower()
    for brand in BRANDS:
        if any(k in name_part for k in brand["keywords"]):
            found.append(_finding("brand_in_fake_domain",
                                  f"Uses the name '{brand['brand']}' but is not an official {brand['brand']} website",
                                  full_host, 3))
            return found

    # 3. Is any part spelled almost like a brand (paytrn vs paytm)?
    pieces = [p for p in re.split(r"[-.]", name_part) if len(p) >= 4]
    for brand in BRANDS:
        for official in brand["domains"]:
            official_name = extract(official).domain.lower()
            if len(official_name) < 4:
                continue
            for piece in pieces:
                if piece != official_name and fuzz.ratio(piece, official_name) >= 72:
                    found.append(_finding("lookalike_domain",
                                          f"Looks like {brand['brand']}'s website ({official}) but is spelled differently",
                                          full_host, 3))
                    return found
    return found


def check_links(message: str) -> dict:
    """Find all links in the message and check each one."""
    findings, domains = [], []

    for ip in IP_URL_PATTERN.findall(message):
        findings.append(_finding("ip_address_link", "Link uses a raw number address instead of a website name", ip, 3))

    for link in find_links(message):
        ext = extract(link)
        if not ext.suffix:        # not a real web address
            continue
        domains.append(".".join(p for p in [ext.subdomain, ext.domain, ext.suffix] if p).lower())
        findings += _check_domain(ext)

    return {"domains": domains, "findings": findings}