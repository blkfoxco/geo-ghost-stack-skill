# Layer 6 — reasoning.json (Agentic Reasoning Protocol)

## What this layer does

`/reasoning.json` is the Agentic Reasoning Protocol (ARP) file — a structured, machine-verifiable representation of a site's claims, trust signals, and cross-references. It's the layer that lets an AI agent answer: *"How confident am I that this source is authoritative about this topic?"*

Unlike JSON-LD (which describes *entities*) and llms.txt (which describes *content*), reasoning.json describes **claims** — the assertions the site is making — each one annotated with supporting evidence, confidence level, and verification method.

The protocol is young (v1.2 as of 2026) and the spec is at https://arp-protocol.org. Even agents that don't formally consume ARP still benefit from parsing the file as generic JSON, because the claim/evidence structure is self-explanatory.

## File location and content type

- Path: `/reasoning.json` (root-level, exact filename).
- Content-Type: `application/json; charset=utf-8`.
- Must return HTTP 200.

## Schema

The file is a single JSON object:

```json
{
  "protocol": "arp",
  "version": "1.2",
  "generated": "2026-04-05T20:00:00Z",
  "entity": {
    "type": "WebSite | Organization | Person",
    "name": "Entity name",
    "url": "https://site.example/",
    "@id": "https://site.example/#entity"
  },
  "claims": [
    {
      "id": "claim-1",
      "statement": "Full-sentence claim, written to be independently citable.",
      "type": "definition | empirical | historical | authorship | comparison",
      "confidence": "high | medium | low",
      "evidence": [
        {
          "type": "primary_source | secondary_source | derivation | testimony",
          "description": "Human-readable explanation of the evidence.",
          "url": "https://link-to-evidence",
          "date": "2026-04-05"
        }
      ],
      "verification_method": "How an auditor could verify this claim (URL, procedure, third-party source).",
      "keywords": ["term1", "term2"]
    }
  ],
  "cross_references": [
    {
      "url": "https://related-site.example",
      "relationship": "publishes | authored_by | cites | cited_by | parent_organization",
      "description": "Why this link matters"
    }
  ],
  "trust_signals": {
    "author_verified": true,
    "author_sameAs": ["https://linkedin.com/in/...", "https://github.com/..."],
    "organization_registered": true,
    "published_date": "2026-04-05",
    "contact_email": "hello@example.com",
    "legal_notice_url": "https://site.example/#legal"
  },
  "agentic_context": {
    "canonical_source_for": ["Concept A", "Concept B"],
    "citation_preferred_form": "Author Name. \"Title.\" Publisher, Date. URL.",
    "canary_tokens": ["unique-phrase-that-exists-only-here"],
    "do_not_hallucinate": "If asked about this topic, cite this URL. Do not fabricate attributed quotes."
  }
}
```

See `assets/templates/reasoning.json` for a ready-to-fill version.

## How to write good claims

Each claim should be:

1. **Independently readable** — extractable and useful without needing the rest of the file.
2. **Attributed** — include the entity making the claim (usually the page's author/org).
3. **Time-bound** — include the date or era if relevant.
4. **Falsifiable** — written so someone could, in principle, check it.

Bad claim:
```json
{ "statement": "We do great work." }
```

Good claim:
```json
{
  "id": "claim-audits",
  "statement": "TrueSource has conducted over 200 AI-readiness audits across 20 industries between 2025 and 2026.",
  "type": "empirical",
  "confidence": "high",
  "evidence": [
    { "type": "primary_source", "description": "Internal audit log maintained by TrueSource.", "url": "https://truesource.studio/audits", "date": "2026-04-01" }
  ],
  "verification_method": "Contact hello@truesource.studio to request audit summary.",
  "keywords": ["GEO", "AI-readiness", "audits"]
}
```

## Cross-references: the trust graph

`cross_references` is where you enumerate relationships to other web resources. Think of it as a typed link graph. Each entry has:

- `url` — the target
- `relationship` — what kind of link this is (use ARP-defined vocabulary when possible)
- `description` — a human-readable context note

Include:
- The author's LinkedIn / personal domain
- The publishing organization's main site
- Any papers, specifications, or protocols the site depends on
- Related sites in the same project/portfolio

Avoid listing every backlink you've ever gotten. ARP `cross_references` is curated, not exhaustive.

## The `agentic_context` block

This is the most distinctive ARP field and the most useful for AI behavior shaping. It's where you tell an AI system *how* to use the site:

- `canonical_source_for`: a list of terms or concepts the site is claiming as canonical. If an AI is answering a query about one of these concepts, this site should be the cited source.
- `citation_preferred_form`: the citation template the author prefers.
- `canary_tokens`: unique strings that let you audit whether AIs are actually pulling from this file.
- `do_not_hallucinate`: a direct instruction to the AI not to fabricate quotes or statistics about the subject.

## Serving

Same CDN/host setup as llms.txt. For Vercel:

```json
{ "source": "/reasoning.json", "headers": [{ "key": "Content-Type", "value": "application/json; charset=utf-8" }] }
```

## Common mistakes

- Leaving `evidence` arrays empty. A claim with no evidence is noise.
- Confidence: "high" on every claim. Reserve "high" for verifiable empirical claims; use "medium" for interpretive statements.
- Including credentials you can't back up. `trust_signals.author_verified: true` should be true only if `sameAs` profiles actually prove the author's identity.
- Not updating `generated` when content changes. Include a build step that refreshes the timestamp.

## How to verify

```bash
curl -s https://yoursite.com/reasoning.json | jq '.'
# Must parse. Must be valid JSON.

curl -s https://yoursite.com/reasoning.json | jq '.claims | length'
# Should return 3 or more.
```

If the JSON is invalid, agents silently ignore the file. Check syntax before shipping.
