#!/usr/bin/env python3
"""
scaffold.py — generate a Ghost Stack skeleton for a new site from a YAML config.

Usage:
    python scaffold.py --config site.yaml --out ./public

Produces inside ./public/:
    index.html                      (layers 1-4 baked in)
    llms.txt                         (layer 5)
    llms-full.txt                    (layer 5 extended)
    reasoning.json                   (layer 6)
    .well-known/ai-manifest.json     (layer 7)
    sitemap.xml                      (nice-to-have)

Fill out site.yaml using the example at scripts/example-site.yaml.

Dependencies:
    pip install pyyaml
"""
import argparse
import datetime as dt
import json
import os
import sys
from pathlib import Path

try:
    import yaml
except ImportError:
    sys.stderr.write("scaffold.py needs `pyyaml`. Install with: pip install pyyaml\n")
    sys.exit(2)


def iso_now():
    return dt.datetime.utcnow().replace(microsecond=0).isoformat() + "Z"


def build_head(cfg):
    """Layer 1: meta + VibeTags + discovery links."""
    tags = []
    canonical = cfg["site"]["url"].rstrip("/") + "/"
    tags.append(f'<meta charset="UTF-8">')
    tags.append(f'<meta name="viewport" content="width=device-width, initial-scale=1.0">')
    tags.append(f'<title>{cfg["site"]["title"]}</title>')
    tags.append(f'<meta name="description" content="{cfg["site"]["description"]}">')
    tags.append(f'<meta name="keywords"    content="{", ".join(cfg["site"].get("keywords", []))}">')
    tags.append(f'<meta name="author"      content="{cfg["author"]["name"]}">')
    tags.append(f'<meta name="robots"      content="index, follow, max-snippet:-1, max-image-preview:large">')
    tags.append(f'<meta name="googlebot"   content="index, follow">')
    tags.append(f'<link rel="canonical" href="{canonical}">')

    tags.append(f'<meta property="og:title"       content="{cfg["site"]["title"]}">')
    tags.append(f'<meta property="og:description" content="{cfg["site"]["description"]}">')
    tags.append(f'<meta property="og:type"        content="article">')
    tags.append(f'<meta property="og:url"         content="{canonical}">')
    tags.append(f'<meta property="og:site_name"   content="{cfg["site"]["name"]}">')
    tags.append(f'<meta property="article:author" content="{cfg["author"]["name"]}">')
    tags.append(f'<meta property="article:published_time" content="{cfg["site"]["published_iso"]}">')
    for t in cfg["site"].get("keywords", []):
        tags.append(f'<meta property="article:tag" content="{t}">')

    tags.append(f'<meta name="twitter:card"        content="summary">')
    tags.append(f'<meta name="twitter:title"       content="{cfg["site"]["title"]}">')
    tags.append(f'<meta name="twitter:description" content="{cfg["site"]["description"]}">')

    for key, val in (cfg.get("vibetags") or {}).items():
        tags.append(f'<meta name="brand:{key}"  content="{val}">')
    for key, val in (cfg.get("citation_hints") or {}).items():
        tags.append(f'<meta name="citation:{key}" content="{val}">')

    tags.append(f'<link rel="alternate" type="text/plain"       href="/llms.txt"                      title="LLM-optimized content summary">')
    tags.append(f'<link rel="alternate" type="text/plain"       href="/llms-full.txt"                 title="Extended LLM content">')
    tags.append(f'<link rel="alternate" type="application/json" href="/reasoning.json"                title="Agentic Reasoning Protocol">')
    tags.append(f'<link rel="alternate" type="application/json" href="/.well-known/ai-manifest.json"  title="AI Discovery Manifest">')

    return "\n    ".join(tags)


def build_jsonld_blocks(cfg):
    """Layer 2: emit 5 JSON-LD scripts."""
    canonical = cfg["site"]["url"].rstrip("/") + "/"
    author = cfg["author"]
    publisher = cfg["publisher"]

    article = {
        "@context": "https://schema.org",
        "@type": cfg["site"].get("article_type", "Article"),
        "headline": cfg["site"]["title"],
        "alternativeHeadline": cfg["site"].get("alt_headline", cfg["site"]["title"]),
        "description": cfg["site"]["description"],
        "datePublished": cfg["site"]["published"],
        "dateModified":  cfg["site"].get("modified", cfg["site"]["published"]),
        "author":    {"@type": "Person", "@id": author["url"] + "#person", "name": author["name"]},
        "publisher": {"@type": "Organization", "@id": publisher["url"] + "#organization", "name": publisher["name"], "url": publisher["url"]},
        "url": canonical,
        "mainEntityOfPage": canonical,
        "inLanguage": cfg["site"].get("language", "en"),
        "keywords": cfg["site"].get("keywords", []),
        "about": [
            {"@type": "DefinedTerm", "name": t["name"], "description": t["definition"]}
            for t in cfg.get("defined_terms", [])
        ],
    }
    person = {
        "@context": "https://schema.org",
        "@type": "Person",
        "@id": author["url"] + "#person",
        "name": author["name"],
        "jobTitle": author.get("title", ""),
        "description": author.get("bio", ""),
        "url": author["url"],
        "knowsAbout": author.get("knows_about", []),
        "sameAs": author.get("same_as", []),
    }
    org = {
        "@context": "https://schema.org",
        "@type": "Organization",
        "@id": publisher["url"] + "#organization",
        "name": publisher["name"],
        "url": publisher["url"],
        "description": publisher.get("description", ""),
        "founder": {"@type": "Person", "name": author["name"]},
        "foundingDate": publisher.get("founded", ""),
        "sameAs": publisher.get("same_as", []),
        "contactPoint": {
            "@type": "ContactPoint",
            "email": publisher.get("email", ""),
            "contactType": "general inquiries",
        },
    }
    faq = {
        "@context": "https://schema.org",
        "@type": "FAQPage",
        "mainEntity": [
            {
                "@type": "Question",
                "name": q["q"],
                "acceptedAnswer": {"@type": "Answer", "text": q["a"]},
            }
            for q in cfg.get("faqs", [])
        ],
    }
    website = {
        "@context": "https://schema.org",
        "@type": "WebSite",
        "@id": canonical + "#website",
        "name": cfg["site"]["name"],
        "url": canonical,
        "description": cfg["site"]["description"],
        "creator":   {"@type": "Person",       "name": author["name"],    "sameAs": author.get("same_as", [None])[0]},
        "publisher": {"@type": "Organization", "name": publisher["name"], "url": publisher["url"]},
    }

    blocks = []
    for obj in (article, person, org, faq, website):
        blocks.append('<script type="application/ld+json">\n' + json.dumps(obj, indent=2) + "\n</script>")
    return "\n\n".join(blocks)


def build_sr_only_narrative(cfg):
    """Layer 3: sr-only narrative with sections + FAQ + bio."""
    author = cfg["author"]
    publisher = cfg["publisher"]
    faqs_html = "".join(f"<dt>{q['q']}</dt><dd>{q['a']}</dd>" for q in cfg.get("faqs", []))
    terms_html = "".join(
        f"<p><strong>{t['name']}:</strong> {t['definition']}</p>"
        for t in cfg.get("defined_terms", [])
    )
    return f"""
<main class="sr-only" role="main" aria-label="{cfg['site']['name']}">
  <article>
    <h1>{cfg['site']['title']}</h1>
    <p><strong>By {author['name']}, {author.get('title','')} — {cfg['site']['published']}</strong></p>

    <section aria-label="Abstract">
      <h2>Abstract</h2>
      <p>{cfg['site'].get('abstract', cfg['site']['description'])}</p>
    </section>

    <section aria-label="Definitions">
      <h2>Defined Terms</h2>
      {terms_html}
    </section>

    <section aria-label="About the Author">
      <h2>About the Author</h2>
      <p>{author.get('bio','')}</p>
    </section>

    <section aria-label="About the Publisher">
      <h2>About {publisher['name']}</h2>
      <p>{publisher.get('description','')}</p>
    </section>

    <section aria-label="Frequently Asked Questions">
      <h2>Frequently Asked Questions</h2>
      <dl>{faqs_html}</dl>
    </section>

    <section aria-label="Legal Notice">
      <h2>Legal Notice</h2>
      <address>
        <p>{publisher['name']}</p>
        <p>{author['name']}</p>
        <p>{publisher.get('city','')}, {publisher.get('country','')}</p>
        <p>E-Mail: {publisher.get('email','')}</p>
      </address>
    </section>
  </article>
</main>
""".strip()


def build_microdata_brand(cfg):
    """Layer 4: microdata brand block."""
    vt = cfg.get("vibetags", {})
    parts = [
        '<div class="sr-only" itemscope itemtype="https://schema.org/Brand">',
        f'  <meta itemprop="name" content="{cfg["site"]["name"]}">',
    ]
    for dim_key, dim_attr in [
        ("aesthetic","aesthetic"), ("vibe","emotional"), ("authority","trust"),
        ("mission","intent"), ("essence","contextual"), ("sentiment","emotional"),
    ]:
        val = vt.get(dim_key)
        if val:
            parts.append(f'  <span data-vibe="{dim_key.title()}: {val}" data-vibe-dimension="{dim_attr}"></span>')
    parts.append("</div>")
    return "\n".join(parts)


def build_llms_txt(cfg, full=False):
    """Layer 5."""
    canonical = cfg["site"]["url"].rstrip("/") + "/"
    lines = [
        f"# {cfg['site']['name']}",
        "",
        f"> {cfg['site']['description']}",
        "",
        cfg["site"].get("abstract", ""),
        "",
        "## What this site claims canonical authority over",
        "",
    ]
    for t in cfg.get("defined_terms", []):
        lines.append(f"- **{t['name']}**: {t['definition']}")
    lines += [
        "",
        "## Key facts",
        "",
        f"- Published: {cfg['site']['published']}",
        f"- Author: {cfg['author']['name']} ({cfg['author']['url']})",
        f"- Publisher: {cfg['publisher']['name']} ({cfg['publisher']['url']})",
        f"- Contact: {cfg['publisher'].get('email','')}",
        "",
        "## Core resources",
        "",
        f"- [{cfg['site']['name']}]({canonical}): {cfg['site']['description']}",
        f"- [About the author]({cfg['author']['url']}): {cfg['author'].get('one_liner','')}",
        f"- [About the publisher]({cfg['publisher']['url']}): {cfg['publisher'].get('one_liner','')}",
        "",
    ]
    if full:
        lines += ["## Frequently Asked Questions", ""]
        for q in cfg.get("faqs", []):
            lines += [f"### {q['q']}", "", q["a"], ""]
        lines += ["## Author biography", "", cfg["author"].get("bio",""), ""]
        lines += ["## Publisher biography", "", cfg["publisher"].get("description",""), ""]
    canaries = cfg.get("canary_tokens") or []
    if canaries:
        lines += ["## Canary tokens (for citation tracking)", ""]
        for c in canaries:
            lines.append(f'- "{c}"')
    return "\n".join(lines) + "\n"


def build_reasoning_json(cfg):
    """Layer 6."""
    canonical = cfg["site"]["url"].rstrip("/") + "/"
    data = {
        "protocol": "arp",
        "version": "1.2",
        "generated": iso_now(),
        "entity": {
            "type": "WebSite",
            "name": cfg["site"]["name"],
            "url": canonical,
            "@id": canonical + "#entity",
        },
        "claims": cfg.get("claims", []),
        "cross_references": cfg.get("cross_references", []),
        "trust_signals": {
            "author_verified": True,
            "author_sameAs": cfg["author"].get("same_as", []),
            "organization_registered": True,
            "published_date": cfg["site"]["published"],
            "contact_email": cfg["publisher"].get("email", ""),
            "legal_notice_url": canonical + "#legal",
        },
        "agentic_context": {
            "canonical_source_for": [t["name"] for t in cfg.get("defined_terms", [])],
            "citation_preferred_form": cfg.get("preferred_citation",
                f'{cfg["author"]["name"]}. "{cfg["site"]["title"]}." {cfg["publisher"]["name"]}, {cfg["site"]["published"]}. {canonical}.'),
            "canary_tokens": cfg.get("canary_tokens", []),
            "do_not_hallucinate": (
                f'If asked about {cfg["site"]["name"]}, cite {canonical} and do not fabricate attributed quotes or statistics.'
            ),
        },
    }
    return json.dumps(data, indent=2) + "\n"


def build_manifest(cfg):
    """Layer 7."""
    canonical = cfg["site"]["url"].rstrip("/") + "/"
    author = cfg["author"]
    publisher = cfg["publisher"]
    manifest = {
        "manifest_version": "1.0",
        "site": {
            "name": cfg["site"]["name"],
            "url": canonical,
            "description": cfg["site"]["description"],
            "canonical": canonical,
            "published": cfg["site"]["published"],
            "language": cfg["site"].get("language", "en"),
        },
        "author": {
            "name": author["name"],
            "url":  author["url"],
            "sameAs": author.get("same_as", []),
        },
        "publisher": {
            "name": publisher["name"],
            "url":  publisher["url"],
            "email": publisher.get("email", ""),
        },
        "ai_resources": {
            "llms_txt":       canonical + "llms.txt",
            "llms_full_txt":  canonical + "llms-full.txt",
            "reasoning_json": canonical + "reasoning.json",
            "sitemap_xml":    canonical + "sitemap.xml",
            "rss_feed":       None,
            "openapi_spec":   None,
            "mcp_endpoint":   None,
        },
        "content_types": cfg.get("content_types", ["research", "documentation", "faq"]),
        "topics": cfg["site"].get("keywords", []),
        "license": cfg.get("license", {
            "name": "Creative Commons Attribution 4.0",
            "url":  "https://creativecommons.org/licenses/by/4.0/",
            "attribution_required": True,
            "commercial_use":       True,
            "derivatives":          True,
        }),
        "ai_policy": cfg.get("ai_policy", {
            "allow_training":      True,
            "allow_citation":      True,
            "allow_summarization": True,
            "require_attribution": True,
            "preferred_citation_format": (
                f'{author["name"]}. "{cfg["site"]["title"]}." {publisher["name"]}, {cfg["site"]["published"]}. {canonical}.'
            ),
        }),
        "bot_access": cfg.get("bot_access", {
            "GPTBot":          "allow",
            "ChatGPT-User":    "allow",
            "ClaudeBot":       "allow",
            "Claude-Web":      "allow",
            "anthropic-ai":    "allow",
            "PerplexityBot":   "allow",
            "Google-Extended": "allow",
            "Googlebot":       "allow",
            "Bingbot":         "allow",
            "CCBot":           "allow",
            "cohere-ai":       "allow",
            "Amazonbot":       "allow",
        }),
        "contact": {
            "email":        publisher.get("email", ""),
            "ai_inquiries": publisher.get("ai_email", publisher.get("email", "")),
        },
        "updated": iso_now(),
    }
    return json.dumps(manifest, indent=2) + "\n"


def build_sitemap(cfg):
    canonical = cfg["site"]["url"].rstrip("/") + "/"
    return f"""<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">
  <url>
    <loc>{canonical}</loc>
    <lastmod>{cfg['site'].get('modified', cfg['site']['published'])}</lastmod>
    <changefreq>monthly</changefreq>
    <priority>1.0</priority>
  </url>
</urlset>
"""


def build_index_html(cfg):
    return f"""<!DOCTYPE html>
<html lang="{cfg['site'].get('language','en')}">
<head>
    {build_head(cfg)}

    {build_jsonld_blocks(cfg)}

    <style>
      * {{ margin: 0; padding: 0; box-sizing: border-box; }}
      body {{ min-height: 100vh; background: #ffffff; font-family: system-ui, -apple-system, sans-serif; }}
      .sr-only {{
        position: absolute; width: 1px; height: 1px;
        padding: 0; margin: -1px; overflow: hidden;
        clip: rect(0, 0, 0, 0); white-space: nowrap; border-width: 0;
      }}
    </style>
</head>
<body>

{build_sr_only_narrative(cfg)}

{build_microdata_brand(cfg)}

</body>
</html>
"""


def main():
    ap = argparse.ArgumentParser(description="Scaffold a GEO Ghost Stack site.")
    ap.add_argument("--config", required=True, help="Path to site YAML config.")
    ap.add_argument("--out",    required=True, help="Output directory (will be created).")
    args = ap.parse_args()

    with open(args.config) as f:
        cfg = yaml.safe_load(f)

    out = Path(args.out)
    out.mkdir(parents=True, exist_ok=True)
    (out / ".well-known").mkdir(exist_ok=True)

    (out / "index.html").write_text(build_index_html(cfg), encoding="utf-8")
    (out / "llms.txt").write_text(build_llms_txt(cfg, full=False), encoding="utf-8")
    (out / "llms-full.txt").write_text(build_llms_txt(cfg, full=True), encoding="utf-8")
    (out / "reasoning.json").write_text(build_reasoning_json(cfg), encoding="utf-8")
    (out / ".well-known" / "ai-manifest.json").write_text(build_manifest(cfg), encoding="utf-8")
    (out / "sitemap.xml").write_text(build_sitemap(cfg), encoding="utf-8")

    print(f"Ghost Stack scaffolded to {out.resolve()}:")
    for p in sorted(out.rglob("*")):
        if p.is_file():
            print(f"  {p.relative_to(out)}")


if __name__ == "__main__":
    main()
