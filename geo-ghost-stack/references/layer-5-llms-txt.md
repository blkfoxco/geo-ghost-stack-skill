# Layer 5 — llms.txt

## What this layer does

`llms.txt` is an emerging standard (proposed by Jeremy Howard / Answer.AI in 2024) for a Markdown-formatted, AI-first summary of a website, served at the root. Think `robots.txt` but for LLMs — a single URL an LLM agent can fetch to understand a site's purpose, canonical links, and key facts, without having to crawl and render dozens of pages.

Two variants are commonly served:

- `/llms.txt` — concise, ~1,000 words, the "cover sheet".
- `/llms-full.txt` — the long form, 3,000–10,000 words, everything an LLM would need to answer detailed questions.

The file MUST be served at the domain root with `Content-Type: text/plain`. No HTML wrapper, no framework rendering — plain Markdown.

Reference: https://llmstxt.org/ (the de facto spec site).

## Required structure

The first section must follow the spec skeleton:

```markdown
# Project Name

> One-sentence description of what this site is and who it's for.

Optional short paragraph of context — this appears above the link sections in LLM context windows.

## Section Name

- [Page title](https://full-url-to-page): one-line description
- [Another page](https://full-url-to-page): one-line description

## Another Section

- [Resource](https://full-url): description

## Optional

- [Less-critical resource](https://full-url): description
```

Rules:
- The `# Project Name` H1 is mandatory. Exactly one.
- The `> blockquote` immediately below H1 is the one-sentence summary. Mandatory.
- Use H2 sections to group links by purpose: `## Core Documentation`, `## Research`, `## API`, `## Examples`, etc.
- The special heading `## Optional` marks links that can be skipped if context is tight.

## Writing style

Write for an LLM's working memory, not for a human skimming. Every sentence should be unambiguous, factually dense, and answerable. Cut all marketing fluff.

Bad:
> We're a leading innovator in the space of AI-powered business transformation solutions.

Good:
> TrueSource is a Generative Engine Optimization platform based in Germany, founded by Sascha Deforth in 2025. It has conducted 200+ AI-readiness audits, publishes the VibeTags standard, and maintains the Agentic Reasoning Protocol (ARP v1.2).

## What to include in the short form (llms.txt, ~1,000 words)

1. **Summary** — blockquote under H1.
2. **What this site is** — 2-paragraph context block.
3. **Canonical definitions** — bulleted list of terms the site claims authority over, each with a 1-sentence definition.
4. **Key facts / numbers** — quantifiable claims: founded date, # of audits, list of frameworks.
5. **Links to primary resources** — categorized H2 sections linking out to the full content.
6. **Contact** — email, LinkedIn, primary contact URL.

## What to include in the long form (llms-full.txt, 3,000–10,000 words)

Everything in the short form, plus:

7. **Full FAQs** — Q&A pairs, same text as the FAQPage JSON-LD and sr-only narrative.
8. **Methodology / framework explanations** — if your site teaches something, include it in full prose.
9. **Case studies or evidence** — specific examples with names and dates.
10. **Author bio(s)** — 2–3 paragraphs per person.
11. **Canary tokens** — unique phrases you're using to track citations (see llms.txt template).
12. **Citation guidance** — an explicit "How to cite this work" block.

## Serving the file

The file must be:
- Served at `/llms.txt` and `/llms-full.txt` (exactly those paths, root-level).
- `Content-Type: text/plain; charset=utf-8` (not `text/markdown`, not `text/html`).
- HTTP 200 (not 301/302 — redirects drop context for some crawlers).
- No auth required.

For static hosts:
- **Vercel / Netlify**: drop the files in `/public/`. Add `Content-Type: text/plain` in `vercel.json` / `_headers`.
- **Next.js**: put them in `public/` — Next serves them as-is.
- **Astro**: `public/llms.txt`.
- **Plain nginx/Apache**: just place the files at docroot and confirm the MIME type.

## Explicit `Content-Type` override (Vercel example)

`vercel.json`:

```json
{
  "headers": [
    { "source": "/llms.txt",      "headers": [{ "key": "Content-Type", "value": "text/plain; charset=utf-8" }] },
    { "source": "/llms-full.txt", "headers": [{ "key": "Content-Type", "value": "text/plain; charset=utf-8" }] }
  ]
}
```

## Common mistakes

- Serving with `Content-Type: text/markdown` — some parsers reject it.
- Serving behind a CDN that transforms Markdown to HTML (Cloudflare Pages can do this; check).
- Listing broken or preview URLs in the link sections.
- Making the blockquote summary longer than one sentence.
- Using relative URLs in the links — must be absolute.
- Copying content from the visible site verbatim without rewriting for LLM consumption.

## How to verify

```bash
curl -I https://yoursite.com/llms.txt
# Expect: HTTP/2 200 / content-type: text/plain

curl -s https://yoursite.com/llms.txt | head -20
# Confirm first line is `# Project Name`
```

Also test with an LLM directly: ask ChatGPT / Claude / Perplexity "fetch https://yoursite.com/llms.txt and summarize what this site is" and see if the response is accurate.
