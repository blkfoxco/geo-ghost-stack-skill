# GEO Audit Checklist

Use this checklist when auditing an existing site by hand (i.e. without running `scripts/audit.py`). Tick each item; tally the results to produce a score.

## Layer 1 — Meta Tags + VibeTags  (weight: 15)

- [ ] `<title>` present, under 60 characters, includes primary concept + brand
- [ ] `<meta name="description">` present, 120–160 chars, entity-dense
- [ ] `<meta name="author">` present
- [ ] `<meta name="robots">` present with `index, follow` and `max-snippet:-1`
- [ ] `<link rel="canonical">` present with correct absolute URL
- [ ] Open Graph tags (`og:title`, `og:description`, `og:type`, `og:url`) all present
- [ ] `article:published_time` in ISO 8601 with timezone
- [ ] Twitter card tags present
- [ ] At least one `brand:*` VibeTag present
- [ ] `citation:finding` or similar quote-extractable one-liner present
- [ ] `<link rel="alternate">` pointing to `/llms.txt`
- [ ] `<link rel="alternate">` pointing to `/reasoning.json`
- [ ] `<link rel="alternate">` pointing to `/.well-known/ai-manifest.json`

## Layer 2 — JSON-LD  (weight: 25 — the heaviest)

- [ ] At least one `Article` / `ScholarlyArticle` / `BlogPosting` schema
- [ ] `Person` schema for the author with `jobTitle`, `description`, `knowsAbout`, `sameAs` ≥ 2 URLs
- [ ] `Organization` schema for the publisher with `url` and `sameAs`
- [ ] `FAQPage` with ≥ 5 Q&A pairs
- [ ] `WebSite` schema with `publisher`
- [ ] At least one `DefinedTerm` in `Article.about` claiming a concept
- [ ] Entities linked by `@id` where applicable
- [ ] All schemas parse (paste into https://validator.schema.org/)
- [ ] No `example.com` or placeholder URLs left in any schema
- [ ] `datePublished` and `dateModified` present and in `YYYY-MM-DD`

## Layer 3 — sr-only Narrative  (weight: 15)

- [ ] `<main class="sr-only">` or equivalent landmark present
- [ ] Narrative word count ≥ 800 words
- [ ] `<h1>` matches the `<title>` / primary concept
- [ ] At least 5 `<section>` blocks with `aria-label` each
- [ ] FAQ `<dl>` matches the JSON-LD FAQPage Q&A
- [ ] Author bio paragraph matches Person schema
- [ ] Legal notice / Impressum block present

## Layer 4 — Microdata  (weight: 10)

- [ ] At least one `itemscope itemtype="Brand"` block
- [ ] Every `<img>` that matters is inside a `<figure itemscope itemtype="ImageObject">`
- [ ] Image alt text follows the [Subject]+[Action]+[Setting]+[Style]+[Credit] pattern
- [ ] At least one inline entity mention with `itemscope itemtype="Person"` or similar
- [ ] `data-vibe-*` attributes used where appropriate

## Layer 5 — llms.txt  (weight: 10)

- [ ] `https://yoursite.com/llms.txt` returns HTTP 200 with `Content-Type: text/plain`
- [ ] File starts with `# Project Name` H1
- [ ] Blockquote one-sentence summary directly under H1
- [ ] At least 3 H2 sections with link lists
- [ ] All links are absolute URLs
- [ ] `/llms-full.txt` also served (3,000+ words)

## Layer 6 — reasoning.json  (weight: 10)

- [ ] `/reasoning.json` returns HTTP 200 with `Content-Type: application/json`
- [ ] File parses as valid JSON
- [ ] `protocol` = `"arp"`, `version` ≥ `"1.2"`
- [ ] ≥ 3 claims, each with evidence and verification_method
- [ ] `cross_references` populated with ≥ 3 typed links
- [ ] `trust_signals.author_sameAs` matches the Person.sameAs from JSON-LD
- [ ] `agentic_context.canonical_source_for` lists concepts the site claims

## Layer 7 — ai-manifest.json  (weight: 10)

- [ ] `/.well-known/ai-manifest.json` returns HTTP 200
- [ ] All URLs in `ai_resources` are live (curl each)
- [ ] `author.sameAs` populated with real profile URLs
- [ ] `license` block explicit with machine-parseable flags
- [ ] `ai_policy` block explicit
- [ ] `bot_access` enumerates at least the 8 major AI bots
- [ ] `updated` timestamp is recent (within 90 days)

## Scoring

Total available: 100 points, weighted as above. A checkbox = full weight / checkbox count for its layer.

- **0–30**: No AI-readable layer at all. Scaffold the whole stack.
- **31–60**: Basic structure. Add JSON-LD, sr-only narrative, and the three file-based layers.
- **61–85**: Good foundation. Focus on entity density and the manifest.
- **86–100**: Shippable. Spot-check for staleness.

## Cross-cutting red flags (deduct 5 points each)

- [ ] `noindex` in meta robots (major problem — unindexable)
- [ ] canonical URL points to staging/preview domain
- [ ] Mismatched facts between JSON-LD, sr-only, and reasoning.json
- [ ] Placeholder text (e.g. "Lorem ipsum", "Your Name Here") anywhere in structured data
- [ ] 302 redirects on any of the root files (llms.txt, reasoning.json, ai-manifest.json)
- [ ] Any JSON-LD block fails schema.org validation

## Quick verification commands

```bash
SITE=https://yoursite.com

curl -sI $SITE/llms.txt                            | head -5
curl -sI $SITE/llms-full.txt                       | head -5
curl -sI $SITE/reasoning.json                      | head -5
curl -sI $SITE/.well-known/ai-manifest.json        | head -5

curl -s $SITE/reasoning.json | jq '.claims | length'
curl -s $SITE/.well-known/ai-manifest.json | jq '.ai_resources'

curl -s $SITE/ | grep -cP '<script type="application/ld\+json">'
# Expect 4 or more.
```
