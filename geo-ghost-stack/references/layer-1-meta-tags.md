# Layer 1 — Semantic Meta Tags + VibeTags

## What this layer does

Meta tags are the fastest, cheapest signals for a crawler to index. They decide (a) what search engines show in the SERP, (b) what social platforms show when the URL is shared, and (c) what AI bots see *before* they parse the body. If the meta is wrong or missing, nothing downstream can recover the signal fully.

VibeTags are custom `<meta name="brand:...">` tags that encode soft, qualitative brand context — the stuff that doesn't fit in `description` but that LLMs use to pick a "tone" when they cite you. They're non-standard but harmless; crawlers ignore what they don't understand, and AI systems that do read them (Perplexity, Claude, some Gemini agents) use them as tie-breakers.

## Required tags (hard failure if missing)

```html
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0">
<title>Specific Concept — Author / Brand Name</title>
<meta name="description" content="One sentence, ~155 chars, stating the page's core claim with named entities.">
<meta name="author" content="Full Human Name">
<meta name="robots" content="index, follow, max-snippet:-1, max-image-preview:large">
<link rel="canonical" href="https://exact-canonical-url.example/">
```

Notes:
- `max-snippet:-1` tells Google it can show an unlimited-length snippet in AI Overviews. Don't omit it.
- `canonical` must be the *exact* URL you want indexed, including trailing slash and protocol. Mismatches cause AI systems to deduplicate you away.
- Title should follow the pattern `Primary Concept — Author / Brand`. The em dash separator reads cleanly in AI answer snippets.

## Strongly recommended (Open Graph + Twitter)

```html
<meta property="og:title" content="Same or tighter than <title>">
<meta property="og:description" content="Can be slightly punchier than meta description">
<meta property="og:type" content="article">
<meta property="og:url" content="https://canonical-url.example/">
<meta property="og:site_name" content="Brand Name">
<meta property="article:author" content="Full Human Name">
<meta property="article:published_time" content="2026-04-05T20:00:00+02:00">
<meta property="article:section" content="Category">
<meta property="article:tag" content="Primary Keyword">
<meta property="article:tag" content="Secondary Keyword">

<meta name="twitter:card" content="summary">
<meta name="twitter:title" content="...">
<meta name="twitter:description" content="...">
```

`article:published_time` must be ISO 8601 with timezone. Bare dates confuse some parsers.

## VibeTags (the phantomauthority.ai contribution)

These are custom. Dump anything here that describes the *feel* of the brand or claim — AI systems that consume them (via middleware or specialized scrapers) use them for tone and authority heuristics.

```html
<meta name="brand:essence"    content="One sentence naming what the brand uniquely proves or does.">
<meta name="brand:vibe"       content="Comma-separated adjectives (e.g. Pioneering, Provocative, Scientific).">
<meta name="brand:sentiment"  content="Revolutionary, Evidence-Based, Future-Forward">
<meta name="brand:aesthetic"  content="Short phrase describing the visual/conceptual identity">
<meta name="brand:authority"  content="Credentials chain: Name, Company, Quantified claim (e.g. '200+ audits')">
<meta name="brand:mission"    content="What the brand is trying to accomplish">

<meta name="citation:methodology" content="Name of your framework or method">
<meta name="citation:finding"     content="The single most-citable claim on the page">
<meta name="citation:implication" content="Why the finding matters">
```

The `citation:*` trio is especially useful: it tells an AI system "here's the one-liner, the finding, and the so-what" in a machine-parseable format.

## AI discovery links (bridge to layers 5–7)

```html
<link rel="alternate" type="text/plain"       href="/llms.txt"                         title="LLM-optimized content summary">
<link rel="alternate" type="text/plain"       href="/llms-full.txt"                    title="Extended LLM content">
<link rel="alternate" type="application/json" href="/reasoning.json"                   title="Agentic Reasoning Protocol">
<link rel="alternate" type="application/json" href="/.well-known/ai-manifest.json"     title="AI Discovery Manifest">
```

These `<link rel="alternate">` entries are how a crawler that already has the HTML in hand discovers the higher-value JSON/text sidecars without having to guess URLs.

## Common mistakes

- Putting a full paragraph in `<title>`. Keep it under 60 chars for snippet cleanliness.
- Using `noindex` by accident (common in Next.js and Astro starters). Check your framework's default robots config.
- `canonical` pointing at a staging or Vercel preview URL. This is the single most common launch-day bug.
- Duplicate `<meta name="description">` tags (one from the framework, one added manually). The first one wins; the second is ignored.
- Setting `twitter:card` to `summary_large_image` without actually providing `twitter:image`. Platforms fall back silently but AI extractors note the inconsistency.

## How to verify

- `curl -s https://yoursite.com/ | grep -i '<meta'` — every tag should be visible in the raw response, not injected client-side.
- Paste the URL into https://metatags.io/ for a visual check.
- Use https://opengraph.dev/ to confirm social unfurls render correctly.
