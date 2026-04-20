#!/usr/bin/env python3
"""
audit.py — score a website's AI-citation readiness across the seven Ghost Stack layers.

Usage:
    python audit.py --url https://example.com
    python audit.py --file /path/to/index.html [--base-url https://example.com]

Outputs a JSON report to stdout. Exit code 0 regardless of score; the score is in the JSON.

Dependencies:
    pip install requests beautifulsoup4
"""
import argparse
import json
import re
import sys
from urllib.parse import urljoin, urlparse

try:
    import requests
    from bs4 import BeautifulSoup
except ImportError:
    sys.stderr.write(
        "audit.py needs `requests` and `beautifulsoup4`. Install with:\n"
        "    pip install requests beautifulsoup4\n"
    )
    sys.exit(2)


UA = "GEO-Ghost-Stack-Audit/1.0 (+https://example.com/bot)"


def fetch(url, timeout=15):
    try:
        r = requests.get(url, timeout=timeout, headers={"User-Agent": UA}, allow_redirects=True)
        return r.status_code, r.headers, r.text
    except requests.RequestException as e:
        return None, None, str(e)


def load_html(args):
    if args.url:
        status, headers, body = fetch(args.url)
        if status != 200:
            sys.stderr.write(f"Fetch failed: {args.url} -> {status}\n")
            sys.exit(1)
        return body, args.url
    else:
        with open(args.file, "r", encoding="utf-8") as f:
            body = f.read()
        base = args.base_url or f"file://{args.file}"
        return body, base


def audit_layer_1_meta(soup):
    """Meta tags + VibeTags — 15 points, 13 checks."""
    checks = {}
    checks["title"]         = bool(soup.find("title") and soup.find("title").get_text(strip=True))
    checks["description"]   = bool(soup.find("meta", attrs={"name": "description"}))
    checks["author"]        = bool(soup.find("meta", attrs={"name": "author"}))
    checks["robots_index"]  = False
    robots = soup.find("meta", attrs={"name": "robots"})
    if robots and "index" in (robots.get("content", "").lower()):
        checks["robots_index"] = True
        if "max-snippet:-1" in robots.get("content", ""):
            checks["robots_index_max_snippet"] = True
    checks.setdefault("robots_index_max_snippet", False)

    checks["canonical"]     = bool(soup.find("link", attrs={"rel": "canonical"}))
    checks["og_title"]      = bool(soup.find("meta", attrs={"property": "og:title"}))
    checks["og_description"]= bool(soup.find("meta", attrs={"property": "og:description"}))
    checks["og_type"]       = bool(soup.find("meta", attrs={"property": "og:type"}))
    checks["og_url"]        = bool(soup.find("meta", attrs={"property": "og:url"}))
    checks["article_published_time"] = bool(soup.find("meta", attrs={"property": "article:published_time"}))
    checks["twitter_card"]  = bool(soup.find("meta", attrs={"name": "twitter:card"}))
    checks["vibetag_brand"] = bool(soup.find("meta", attrs={"name": re.compile(r"^brand:")}))
    checks["citation_hint"] = bool(soup.find("meta", attrs={"name": re.compile(r"^citation:")}))
    checks["alternate_llms_txt"] = any(
        (l.get("href") or "").endswith("llms.txt")
        for l in soup.find_all("link", attrs={"rel": "alternate"})
    )
    checks["alternate_reasoning_json"] = any(
        "reasoning.json" in (l.get("href") or "")
        for l in soup.find_all("link", attrs={"rel": "alternate"})
    )
    checks["alternate_ai_manifest"] = any(
        "ai-manifest" in (l.get("href") or "")
        for l in soup.find_all("link", attrs={"rel": "alternate"})
    )
    passed = sum(1 for v in checks.values() if v)
    return {
        "weight": 15,
        "checks_total": len(checks),
        "checks_passed": passed,
        "score": round(15 * passed / len(checks), 2),
        "details": checks,
    }


def audit_layer_2_jsonld(soup):
    """JSON-LD schemas — 25 points, 9 checks."""
    scripts = soup.find_all("script", attrs={"type": "application/ld+json"})
    parsed = []
    parse_errors = []
    for s in scripts:
        raw = (s.string or s.get_text() or "").strip()
        if not raw:
            continue
        try:
            parsed.append(json.loads(raw))
        except json.JSONDecodeError as e:
            parse_errors.append(str(e))

    types_found = set()
    for block in parsed:
        blocks = block if isinstance(block, list) else [block]
        for b in blocks:
            t = b.get("@type") if isinstance(b, dict) else None
            if isinstance(t, list):
                types_found.update(t)
            elif t:
                types_found.add(t)

    checks = {
        "has_article_type": bool(types_found & {"Article", "ScholarlyArticle", "BlogPosting", "NewsArticle"}),
        "has_person":       "Person" in types_found,
        "has_organization": bool(types_found & {"Organization", "ResearchOrganization", "Corporation", "NGO"}),
        "has_faqpage":      "FAQPage" in types_found,
        "has_website":      "WebSite" in types_found,
        "has_defined_term": any(
            _deep_find_type(b, "DefinedTerm") for b in parsed
        ),
        "no_parse_errors":  len(parse_errors) == 0,
        "no_example_urls":  not any("example.com" in json.dumps(b) for b in parsed),
        "has_dates":        any(
            _deep_find_key(b, "datePublished") or _deep_find_key(b, "dateModified") for b in parsed
        ),
    }
    passed = sum(1 for v in checks.values() if v)
    return {
        "weight": 25,
        "checks_total": len(checks),
        "checks_passed": passed,
        "score": round(25 * passed / len(checks), 2),
        "details": checks,
        "types_found": sorted(types_found),
        "parse_errors": parse_errors,
    }


def _deep_find_type(obj, type_name):
    if isinstance(obj, dict):
        if obj.get("@type") == type_name:
            return True
        return any(_deep_find_type(v, type_name) for v in obj.values())
    if isinstance(obj, list):
        return any(_deep_find_type(v, type_name) for v in obj)
    return False


def _deep_find_key(obj, key):
    if isinstance(obj, dict):
        if key in obj:
            return True
        return any(_deep_find_key(v, key) for v in obj.values())
    if isinstance(obj, list):
        return any(_deep_find_key(v, key) for v in obj)
    return False


def audit_layer_3_sr_only(soup):
    """SR-only narrative — 15 points, 5 checks."""
    sr_elements = soup.find_all(class_="sr-only")
    word_count = 0
    for el in sr_elements:
        word_count += len(el.get_text(" ", strip=True).split())

    has_main = any(el.name == "main" for el in sr_elements) or bool(
        soup.find("main", class_="sr-only")
    )

    sections_with_arialabel = sum(
        1 for s in soup.find_all("section", attrs={"aria-label": True})
    )
    dl_faq = bool(soup.find("dl") and soup.find_all("dt"))

    checks = {
        "has_sr_only_main":        has_main,
        "word_count_800_plus":     word_count >= 800,
        "word_count_300_plus":     word_count >= 300,
        "at_least_5_sections":     sections_with_arialabel >= 5,
        "has_faq_dl":              dl_faq,
    }
    passed = sum(1 for v in checks.values() if v)
    return {
        "weight": 15,
        "checks_total": len(checks),
        "checks_passed": passed,
        "score": round(15 * passed / len(checks), 2),
        "details": checks,
        "sr_only_word_count": word_count,
    }


def audit_layer_4_microdata(soup):
    """Microdata — 10 points, 5 checks."""
    itemscopes = soup.find_all(attrs={"itemscope": True})
    types = [el.get("itemtype", "") for el in itemscopes]

    checks = {
        "has_any_itemscope":         len(itemscopes) >= 1,
        "has_brand":                 any("Brand" in t for t in types),
        "has_imageobject_or_person": any(("ImageObject" in t) or ("Person" in t) for t in types),
        "has_data_vibe":             bool(soup.find(attrs={"data-vibe": True})),
        "images_have_alt":           all(
            (img.get("alt") or "").strip() != "" for img in soup.find_all("img")
        ) if soup.find_all("img") else True,
    }
    passed = sum(1 for v in checks.values() if v)
    return {
        "weight": 10,
        "checks_total": len(checks),
        "checks_passed": passed,
        "score": round(10 * passed / len(checks), 2),
        "details": checks,
        "itemscope_count": len(itemscopes),
    }


def audit_layer_5_llms_txt(base_url):
    """llms.txt and llms-full.txt — 10 points, 4 checks."""
    if not base_url.startswith("http"):
        return {"weight": 10, "score": 0, "details": {"note": "no base URL; cannot fetch"}}
    llms = urljoin(base_url, "/llms.txt")
    llms_full = urljoin(base_url, "/llms-full.txt")
    s1, h1, b1 = fetch(llms)
    s2, h2, b2 = fetch(llms_full)
    ct1 = (h1 or {}).get("content-type", "").lower() if h1 else ""
    checks = {
        "llms_txt_200":           s1 == 200,
        "llms_txt_text_plain":    "text/plain" in ct1,
        "llms_txt_has_h1_and_bq": bool(b1 and re.search(r"^# ", b1, re.M) and ">" in b1[:500]) if s1 == 200 else False,
        "llms_full_txt_200":      s2 == 200,
    }
    passed = sum(1 for v in checks.values() if v)
    return {
        "weight": 10,
        "checks_total": len(checks),
        "checks_passed": passed,
        "score": round(10 * passed / len(checks), 2),
        "details": checks,
    }


def audit_layer_6_reasoning(base_url):
    """reasoning.json — 10 points, 5 checks."""
    if not base_url.startswith("http"):
        return {"weight": 10, "score": 0, "details": {"note": "no base URL; cannot fetch"}}
    url = urljoin(base_url, "/reasoning.json")
    s, h, b = fetch(url)
    if s != 200:
        return {"weight": 10, "score": 0, "details": {"status": s, "fetch_error": b}}
    try:
        data = json.loads(b)
    except json.JSONDecodeError as e:
        return {"weight": 10, "score": 0, "details": {"parse_error": str(e)}}
    checks = {
        "protocol_is_arp":           data.get("protocol") == "arp",
        "version_1_2_or_later":      str(data.get("version", "0")) >= "1.2",
        "has_3_plus_claims":         len(data.get("claims") or []) >= 3,
        "has_cross_references":      len(data.get("cross_references") or []) >= 1,
        "has_trust_signals":         bool(data.get("trust_signals")),
    }
    passed = sum(1 for v in checks.values() if v)
    return {
        "weight": 10,
        "checks_total": len(checks),
        "checks_passed": passed,
        "score": round(10 * passed / len(checks), 2),
        "details": checks,
    }


def audit_layer_7_manifest(base_url):
    """ai-manifest.json — 10 points, 6 checks."""
    if not base_url.startswith("http"):
        return {"weight": 10, "score": 0, "details": {"note": "no base URL; cannot fetch"}}
    url = urljoin(base_url, "/.well-known/ai-manifest.json")
    s, h, b = fetch(url)
    if s != 200:
        return {"weight": 10, "score": 0, "details": {"status": s}}
    try:
        data = json.loads(b)
    except json.JSONDecodeError as e:
        return {"weight": 10, "score": 0, "details": {"parse_error": str(e)}}
    checks = {
        "has_site":         bool(data.get("site")),
        "has_author_sameAs":len((data.get("author") or {}).get("sameAs") or []) >= 1,
        "has_ai_resources": bool(data.get("ai_resources")),
        "has_license":      bool(data.get("license")),
        "has_ai_policy":    bool(data.get("ai_policy")),
        "has_bot_access":   len(data.get("bot_access") or {}) >= 5,
    }
    passed = sum(1 for v in checks.values() if v)
    return {
        "weight": 10,
        "checks_total": len(checks),
        "checks_passed": passed,
        "score": round(10 * passed / len(checks), 2),
        "details": checks,
    }


def grade(score):
    if score <= 30: return "0-30: No AI-readable layer. Scaffold the whole stack."
    if score <= 60: return "31-60: Basic meta only. Add JSON-LD, sr-only, and all three file-based layers."
    if score <= 85: return "61-85: Good foundation. Focus on entity density and manifest."
    return "86-100: Shippable. Check for staleness."


def main():
    p = argparse.ArgumentParser(description="GEO Ghost Stack audit.")
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--url", help="Remote URL to audit.")
    src.add_argument("--file", help="Local HTML file to audit.")
    p.add_argument("--base-url", help="Base URL (for local file audits, needed to fetch sidecar files).")
    p.add_argument("--no-fetch-sidecars", action="store_true", help="Skip HTTP fetches of llms.txt/reasoning.json/manifest.")
    args = p.parse_args()

    html, base_url = load_html(args)
    soup = BeautifulSoup(html, "html.parser")

    report = {
        "source": args.url or args.file,
        "base_url": base_url,
        "layers": {
            "1_meta_vibetags":   audit_layer_1_meta(soup),
            "2_jsonld":          audit_layer_2_jsonld(soup),
            "3_sr_only":         audit_layer_3_sr_only(soup),
            "4_microdata":       audit_layer_4_microdata(soup),
        },
    }

    if args.no_fetch_sidecars or not base_url.startswith("http"):
        report["layers"]["5_llms_txt"]  = {"weight": 10, "score": 0, "details": {"note": "skipped"}}
        report["layers"]["6_reasoning"] = {"weight": 10, "score": 0, "details": {"note": "skipped"}}
        report["layers"]["7_manifest"]  = {"weight": 10, "score": 0, "details": {"note": "skipped"}}
    else:
        report["layers"]["5_llms_txt"]  = audit_layer_5_llms_txt(base_url)
        report["layers"]["6_reasoning"] = audit_layer_6_reasoning(base_url)
        report["layers"]["7_manifest"]  = audit_layer_7_manifest(base_url)

    total = round(sum(l["score"] for l in report["layers"].values()), 2)
    report["score"] = total
    report["grade"] = grade(total)
    report["missing"] = [k for k, v in report["layers"].items() if v["score"] < v["weight"] * 0.5]

    print(json.dumps(report, indent=2, sort_keys=False))


if __name__ == "__main__":
    main()
