# Layer 7 — /.well-known/ai-manifest.json

## What this layer does

`/.well-known/ai-manifest.json` is the top-level discovery file that tells AI agents everything else this site offers them — llms.txt, reasoning.json, sitemap, JSON-LD feeds, API endpoints, contact, license, bot preferences.

It's analogous to `/.well-known/security.txt` (RFC 9116) but scoped to AI consumption. No single standards body has published a canonical schema yet (as of early 2026), but a de facto shape has emerged and is what phantomauthority.ai serves.

By placing this file at the IETF-reserved `/.well-known/` path, it becomes findable by any agent that knows the convention, without having to read the HTML.

## File location and content type

- Path: `/.well-known/ai-manifest.json` (exact)
- Content-Type: `application/json; charset=utf-8`
- HTTP 200, no auth
- Must be accessible via HTTPS without redirects

## Schema

```json
{
  "manifest_version": "1.0",
  "site": {
    "name": "Site Name",
    "url": "https://site.example/",
    "description": "One sentence describing the site.",
    "canonical": "https://site.example/",
    "published": "2026-04-05",
    "language": "en"
  },
  "author": {
    "name": "Author Full Name",
    "url": "https://author-domain.example/",
    "sameAs": [
      "https://linkedin.com/in/authorhandle",
      "https://github.com/authorhandle"
    ]
  },
  "publisher": {
    "name": "Organization Name",
    "url": "https://org.example/",
    "email": "contact@org.example"
  },
  "ai_resources": {
    "llms_txt":         "https://site.example/llms.txt",
    "llms_full_txt":    "https://site.example/llms-full.txt",
    "reasoning_json":   "https://site.example/reasoning.json",
    "sitemap_xml":      "https://site.example/sitemap.xml",
    "rss_feed":         "https://site.example/feed.xml",
    "openapi_spec":     null,
    "mcp_endpoint":     null
  },
  "content_types": [
    "research",
    "documentation",
    "faq",
    "definitions"
  ],
  "topics": [
    "Generative Engine Optimization",
    "AI Citation Authority",
    "Structured Data"
  ],
  "license": {
    "name": "Creative Commons Attribution-NonCommercial-NoDerivatives 4.0",
    "url": "https://creativecommons.org/licenses/by-nc-nd/4.0/",
    "attribution_required": true,
    "commercial_use": false,
    "derivatives": false
  },
  "ai_policy": {
    "allow_training": true,
    "allow_citation": true,
    "allow_summarization": true,
    "require_attribution": true,
    "preferred_citation_format": "Author. \"Title.\" Publisher, Date. URL."
  },
  "bot_access": {
    "GPTBot":         "allow",
    "ClaudeBot":      "allow",
    "Claude-Web":     "allow",
    "PerplexityBot":  "allow",
    "Google-Extended":"allow",
    "CCBot":          "allow",
    "anthropic-ai":   "allow",
    "cohere-ai":      "allow"
  },
  "contact": {
    "email":        "hello@example.com",
    "ai_inquiries": "ai@example.com"
  },
  "updated": "2026-04-05T20:00:00Z"
}
```

See `assets/templates/ai-manifest.json` for a fill-in template.

## Key design decisions

### `ai_policy` vs. `robots.txt`

`robots.txt` says "can you crawl this URL?". `ai_policy` says "once you've crawled it, what are you allowed to do with it?". They complement each other:

- If you want training blocked, set both `robots.txt` `User-agent: GPTBot Disallow: /` **and** `ai_policy.allow_training: false`.
- Setting `allow_training: false` in the manifest while leaving `robots.txt` wide open is ambiguous — some bots honor the manifest, some don't. Be explicit in both.

### `bot_access` per-bot grants

List every bot you care about. `allow` / `disallow` per bot. Current meaningful ones as of April 2026:

- `GPTBot` (OpenAI training)
- `ChatGPT-User` (OpenAI browsing)
- `ClaudeBot` / `Claude-Web` / `anthropic-ai` (Anthropic)
- `PerplexityBot`
- `Google-Extended` (Google's AI training opt-out signal)
- `Googlebot` (Google search)
- `Bingbot`
- `CCBot` (Common Crawl)
- `cohere-ai` (Cohere)
- `Amazonbot`
- `Meta-ExternalAgent` / `FacebookBot` (Meta)
- `Bytespider` (ByteDance / TikTok)

### License clarity

AI systems increasingly respect explicit license metadata. If you want attribution, say so in machine-parseable form. `attribution_required: true` plus a `preferred_citation_format` is the most actionable pair.

## Serving

For Vercel:

```json
{
  "source": "/.well-known/ai-manifest.json",
  "headers": [{ "key": "Content-Type", "value": "application/json; charset=utf-8" }]
}
```

For Next.js, place the file at `public/.well-known/ai-manifest.json`. For Astro, same — `public/.well-known/`. For a plain static host, just mkdir the `.well-known` directory at docroot.

Note: some hosts (Cloudflare Pages, older Netlify configs) hide dotfiles by default. Confirm `curl https://yoursite.com/.well-known/ai-manifest.json` actually returns 200, not 404.

## Optional: also serve `/.well-known/security.txt`

While you're at `/.well-known/`, add `security.txt` too (RFC 9116). It's unrelated to GEO but lives at the same path and signals the site is a well-run, real entity — which is a trust signal AI systems pick up on.

## Common mistakes

- Typo'd path (`well-known` without the dot, `ai_manifest.json` instead of `ai-manifest.json`).
- Setting every bot to `allow` without actually wanting training. Decide *before* publishing.
- Listing resource URLs that don't exist yet (broken promises in the manifest look worse than not listing them).
- Not updating `updated` when content changes.

## How to verify

```bash
curl -sI https://yoursite.com/.well-known/ai-manifest.json
# Expect: HTTP/2 200, content-type: application/json

curl -s https://yoursite.com/.well-known/ai-manifest.json | jq '.ai_resources'
# Check that every listed resource URL also returns 200.
```

If an AI bot that respects this manifest encounters an invalid or 404 manifest, it falls back to generic robots.txt + no license info — which costs you attribution.
