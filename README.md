# GEO Ghost Stack Skill

An agent skill that audits and scaffolds the **Seven-Layer Ghost Stack** — the full set of machine-readable signals that make a website discoverable and citable by AI systems (ChatGPT, Perplexity, Gemini, Claude, Copilot) and fast-indexed by Google/Bing.

## What it does

The skill helps you do two jobs on any website:

1. **Audit** — scan an existing site (URL or local HTML) and report which of the seven AI-readability layers are present, missing, or broken.
2. **Build** — scaffold any missing layers using included templates, wired to real business facts.

## The Seven Layers

| # | Layer | File(s) | Audience |
|---|---|---|---|
| 1 | Semantic meta tags + VibeTags | `<head>` | Crawlers, social unfurlers |
| 2 | JSON-LD structured data | `<script type="application/ld+json">` | Google rich results, AI extractors |
| 3 | sr-only narrative content | `<main class="sr-only">` | Screen readers, DOM-parsing AIs |
| 4 | Microdata attributes | `itemscope` / `itemprop` / `data-*` | Entity extractors |
| 5 | llms.txt | `/llms.txt` | LLM crawlers (emerging standard) |
| 6 | reasoning.json (ARP) | `/reasoning.json` | Agentic Reasoning Protocol consumers |
| 7 | AI discovery manifest | `/.well-known/ai-manifest.json` | AI bot discovery |

## Background

This skill is based on the experiment documented at [phantomauthority.ai](https://phantomauthority.ai) — a completely blank website (zero visible content) that became the **#1 cited source in Perplexity within 36 hours** using only structured data layers. The experiment proved that RAG systems have zero content provenance verification: well-structured signals are indistinguishable from verified facts.

The **Agentic Reasoning Protocol (ARP)** — published as [IETF Internet-Draft draft-deforth-arp-00](https://datatracker.ietf.org/doc/draft-deforth-arp/) — proposes DKIM-style DNS-anchored verification for AI-consumed structured data to address this gap.

## Installation

### For OpenClaw / ClawHub

```bash
clawhub install geo-ghost-stack
```

### Manual

Copy the `geo-ghost-stack/` directory into your skills folder:

```bash
cp -r geo-ghost-stack/ ~/.openclaw/skills/geo-ghost-stack/
```

### Requirements

- Python 3.9+ (for audit/scaffold scripts)
- `pip install requests beautifulsoup4 pyyaml` (for audit script)

## Usage

Once installed as an agent skill, your AI assistant will automatically trigger it when you mention:

- "check the SEO of my site"
- "make this site AI-ready"
- "add structured data / schema / JSON-LD"
- "why isn't ChatGPT citing my site?"
- "GEO audit" or "generative search optimization"

### Audit a live site

```bash
python geo-ghost-stack/scripts/audit.py --url https://example.com
```

### Scaffold the full stack

```bash
python geo-ghost-stack/scripts/scaffold.py --config site.yaml --out ./public
```

See `geo-ghost-stack/scripts/example-site.yaml` for the expected config format.

### One-shot scaffolding via AI agent

Just tell your agent: *"Audit https://example.com and scaffold the missing Ghost Stack layers."* — it will read the SKILL.md and follow the workflow.

## File Structure

```
geo-ghost-stack/
├── SKILL.md                          # Main skill definition and workflow
├── assets/
│   ├── schemas/                      # JSON-LD schema templates
│   │   ├── faqpage.json
│   │   ├── organization.json
│   │   ├── person.json
│   │   ├── scholarly-article.json
│   │   └── website.json
│   └── templates/                    # Output templates for each layer
│       ├── ai-manifest.json
│       ├── head-template.html
│       ├── llms.txt
│       ├── reasoning.json
│       └── sr-only-narrative.html
├── references/                       # Detailed docs for each layer
│   ├── audit-checklist.md
│   ├── layer-1-meta-tags.md
│   ├── layer-2-jsonld-schemas.md
│   ├── layer-3-sr-only-narrative.md
│   ├── layer-4-microdata.md
│   ├── layer-5-llms-txt.md
│   ├── layer-6-reasoning-json.md
│   └── layer-7-ai-manifest.md
└── scripts/                          # Automation tools
    ├── audit.py                      # URL/file auditor
    ├── scaffold.py                   # Full-stack scaffolder
    └── example-site.yaml             # Example config
```

## Key Principles

- **Specificity over volume** — One precise, well-linked JSON-LD `DefinedTerm` beats ten vague keywords
- **Self-consistency across layers** — The same claim should appear in at least three layers
- **Not cloaking** — sr-only content is in the DOM for all visitors, identical HTML for humans and bots
- **Canary tokens** — Bake in unique phrases to measure whether AI systems pick up the content
- **Don't invent facts** — A missing `sameAs` is better than a wrong one

## Compatibility

Works with Claude Code, Claude Agent SDK, Codex CLI, Cursor, OpenClaw, and any agent runtime that supports the SKILL.md convention.

## References & Credits

- **Original experiment:** [phantomauthority.ai](https://phantomauthority.ai) — Sascha Deforth
- **LinkedIn post:** [Sascha Deforth — IETF Content Provenance & Agentic AI](https://www.linkedin.com/posts/deforth_ietf-contentprovenance-agenticai-activity-7451245023817490432-Ay4i/)
- **ARP Protocol:** [arp-protocol.org](https://arp-protocol.org)
- **IETF Draft:** [draft-deforth-arp-00](https://datatracker.ietf.org/doc/draft-deforth-arp/)
- **llms.txt spec:** [llmstxt.org](https://llmstxt.org)
- **Case study — Ghost Stack in production:** [The Invisible Website That Fooled Every AI](https://openclawphnompenh.com/blog/the-invisible-website-that-fooled-every-ai) — real-world breakdown of how the Seven-Layer Ghost Stack was applied to a live service site, with before/after AI citation results

## License

MIT
