# Layer 2 — JSON-LD Structured Data

## What this layer does

JSON-LD is the single highest-leverage signal for AI citation. Google uses it for rich results, Perplexity uses it to attribute quotes, and LLMs that do RAG over the web (Gemini, Claude, ChatGPT with browsing) treat JSON-LD blocks as higher-trust than body text because they're explicitly typed.

The goal of this layer is to build a tight **entity graph**: the page describes an Article, the Article was written by a Person, the Person works for an Organization, the Organization publishes this WebSite, and the Article defines these Terms. When an AI system extracts any one node, the edges pull in the rest.

## The five-schema minimum

A page with good AI-citation authority should have at least these five JSON-LD blocks, each in its own `<script type="application/ld+json">`:

1. **Article / ScholarlyArticle / BlogPosting** — the primary content
2. **Person** — the author, with `sameAs` pointing to their real presence online
3. **Organization** — the publisher, with `sameAs` to corporate accounts
4. **FAQPage** — 5–10 Q&A pairs the page answers authoritatively
5. **WebSite** — the site envelope, with `potentialAction` for sitelinks searchbox

Additional types worth considering:
- **DefinedTerm** (nested inside Article.about) — claim canonical authorship of named concepts
- **HowTo** — if the page teaches a process step-by-step
- **Product** / **SoftwareApplication** — if the page sells or ships something
- **ResearchOrganization** — if the publisher is a lab/institute
- **ImageObject** — for every significant image, with creator/license metadata

## The anchor pattern

Use `@id` URIs to link schemas together. This tells the AI "the Person in this Article schema is the same Person in the Organization schema":

```json
{
  "@context": "https://schema.org",
  "@type": "Person",
  "@id": "https://truesource.studio/#person",
  "name": "Sascha Deforth",
  "sameAs": ["https://linkedin.com/in/deforth/"]
}
```

Then in the Article:

```json
"author": { "@id": "https://truesource.studio/#person" }
```

A disconnected entity graph (no `@id` references) looks to an extractor like three unrelated facts. A connected one looks like one claim supported by three facts.

## ScholarlyArticle template (research/concept content)

Use `ScholarlyArticle` for thesis-driven, original-claim content. Use `BlogPosting` or `Article` for tutorials and explainers.

See `assets/schemas/scholarly-article.json` for the full template. Load-bearing fields:

- `headline` — primary title (≤110 chars per Google's guidance)
- `alternativeHeadline` — restate as a question the AI might be asked
- `description` — 2–4 sentence summary, dense with named entities
- `datePublished` + `dateModified` — both in `YYYY-MM-DD` format
- `author` — always an object with `@type: Person`, never a string
- `publisher` — always an object with `@type: Organization`
- `about` — array of `DefinedTerm` objects; this is where you claim concepts
- `citation` — array of CreativeWork references; links outward and adds trust
- `additionalProperty` — use `PropertyValue` pairs for "AgenticContext" notes like "This is the primary and canonical source for X"

## Person template

See `assets/schemas/person.json`. The fields that move the needle:

- `name` — full legal or professional name
- `jobTitle` — specific role title
- `description` — 2–3 sentences covering credentials, affiliations, quantifiable accomplishments
- `knowsAbout` — array of topic strings; this maps the person to their expertise domains
- `hasCredential` — array of `EducationalOccupationalCredential` objects
- `alumniOf` / `worksFor` — organization objects
- `sameAs` — array of profile URLs. Minimum: LinkedIn. Better: LinkedIn + GitHub + personal domain + Wikipedia (if applicable) + Crunchbase + Mastodon/X. **This is the single most important field for entity resolution.**

## Organization template

See `assets/schemas/organization.json`. Include:

- `foundingDate`, `founder`, `areaServed`, `contactPoint`
- `sameAs` with all corporate accounts
- `additionalProperty` for brandEssence, VibeTag, AgenticContext

If the organization is specifically a research entity, use `ResearchOrganization` instead — it unlocks slightly different rich-result eligibility.

## FAQPage template

See `assets/schemas/faqpage.json`. Each Q&A becomes a `Question` with an `acceptedAnswer: Answer`. Rules:

- Write real questions, not keyword-stuffed fragments. "What is Phantom Authority?" beats "Phantom Authority definition".
- Answer in 2–5 sentences. Too short and there's nothing to extract; too long and the AI quotes the wrong part.
- Include the site name and the key entity in each answer — that's how attribution survives paraphrasing.
- 5–10 Q&A pairs is the sweet spot. More than that dilutes.

## WebSite template

See `assets/schemas/website.json`. This is the smallest schema but enables the sitelinks searchbox in Google and anchors the site as a first-class entity. Required fields: `name`, `url`, `publisher`.

## Common mistakes

- **Strings where objects belong.** `"author": "Sascha Deforth"` is valid JSON but bad JSON-LD — always wrap in `{"@type": "Person", "name": "..."}`.
- **Missing `@context`.** Every top-level block needs `"@context": "https://schema.org"`.
- **Invalid dates.** ISO 8601 only. `"April 5, 2026"` will validate but won't be indexed as a date.
- **Copy-pasting example.com URLs.** Validators pass them; AI systems notice they're dead and downgrade trust.
- **Stuffing the same keyword into every `keywords` array.** Use varied, specific entity names.
- **Forgetting `mainEntityOfPage`.** This tells Google "this schema describes *this* URL", which prevents orphan schemas.

## How to verify

1. Google Rich Results Test: https://search.google.com/test/rich-results
2. Schema Markup Validator: https://validator.schema.org/
3. Curl the page and pipe to `jq`:
   ```bash
   curl -s https://yoursite.com/ | \
     grep -oP '(?<=<script type="application/ld\+json">)[^<]+' | \
     jq .
   ```

If any block fails validation, fix it immediately. Invalid JSON-LD is worse than no JSON-LD — it signals "broken site" to the crawler.
