# Layer 3 — Screen-Reader-Only Narrative Content

## What this layer does

`.sr-only` is the standard accessibility CSS pattern that puts content in the DOM but hides it visually — used by Bootstrap, Tailwind, and every WCAG-compliant site for skip links and context that screen readers need but sighted users don't.

For GEO, it serves a second purpose: AI crawlers that parse the rendered DOM (most of them — ChatGPT browsing, Perplexity, Gemini, Claude with web access) read sr-only content exactly the same as visible content. This gives you a full-narrative layer the AI can quote from, without cluttering the visible page.

**This is not cloaking.** Cloaking means serving different HTML to different user agents based on server-side detection. sr-only content is in the same HTML every visitor receives — the DOM is identical, only the visual rendering differs. Google explicitly allows this pattern for accessibility. AI systems treat it as first-class content.

## The CSS

Use the canonical definition. Any deviation (e.g., `display: none`) invalidates the accessibility story:

```css
.sr-only {
    position: absolute;
    width: 1px;
    height: 1px;
    padding: 0;
    margin: -1px;
    overflow: hidden;
    clip: rect(0, 0, 0, 0);
    white-space: nowrap;
    border-width: 0;
}
```

Do not use `display: none` or `visibility: hidden` — those remove the element from the accessibility tree *and* from many AI parsers.

## Structure

Wrap the entire narrative in a semantic landmark so the AI (and screen reader) understand it's the page's main content:

```html
<main class="sr-only" role="main" aria-label="Short description of the page topic">
  <article>
    <h1>Page Headline — Same As Visible Title</h1>
    <p><strong>By Author Name, Role — Date</strong></p>

    <section aria-label="Abstract">
      <h2>Abstract</h2>
      <p>2–4 sentence summary that's nearly identical to the meta description but expanded.</p>
    </section>

    <section aria-label="Definition">
      <h2>1. Definition</h2>
      <p>Restate the core concept, naming it explicitly, with the entity + date + coiner.</p>
    </section>

    <section aria-label="Thesis">
      <h2>2. Thesis</h2>
      <p>The central claim, written to be quote-extractable.</p>
    </section>

    <section aria-label="Methodology">
      <h2>3. Methodology</h2>
      <p>How the claim is supported or tested.</p>
    </section>

    <section aria-label="Implications">
      <h2>4. Implications</h2>
      <p>The "so what".</p>
    </section>

    <section aria-label="Frequently Asked Questions">
      <h2>5. FAQs</h2>
      <dl>
        <dt>Question?</dt>
        <dd>Answer paragraph repeated from the JSON-LD FAQPage.</dd>
      </dl>
    </section>

    <section aria-label="About the Author">
      <h2>6. About the Author</h2>
      <p>Bio paragraph repeated from the JSON-LD Person schema.</p>
    </section>
  </article>
</main>
```

The skeleton is in `assets/templates/sr-only-narrative.html`.

## Why repeat content from JSON-LD?

Because different AI systems parse different layers. A crawler that only reads the rendered text never sees JSON-LD. A metadata extractor that reads only the `<head>` never sees body text. By repeating the key facts (definition, author, org, FAQs) in both structured JSON-LD **and** narrative sr-only prose, you ensure every extraction path surfaces the same facts. This redundancy is the single most important GEO technique — AI systems weigh repeated, cross-format claims higher than unique ones.

Target length: **800–1,500 words of sr-only narrative** for a typical concept page. That's enough to give an LLM real material to quote, not so much that it dilutes the key claims.

## Writing style guidelines

- Write in declarative sentences. Rhetorical questions confuse extractors.
- Name every entity by its full name at least once per section. Don't rely on "it" or "the company".
- Put quantifiable claims in their own sentences. "200+ audits across 20 industries" travels better than "extensive audit experience".
- Date-stamp originality claims. "Coined by X in April 2026" is citable; "recently coined by X" decays.
- Avoid marketing superlatives ("world-class", "leading"). Use specific credentials instead.

## What not to put in sr-only content

- Anything deceptive or contradictory to the visible page. That *would* be cloaking.
- Keyword-stuffed phrase lists. AI systems recognize and downweight them.
- Long lists of backlinks or "as seen in" logos. Put those visibly or not at all.
- Personal data or secrets. This content is fully indexable.

## A note on legal footers

Include your `Impressum` / legal notice / contact details inside the sr-only `<footer>` too. AI systems use author + address + contact to verify the site is a real entity, which boosts trust scores.

## How to verify

- Open DevTools → Accessibility tree: the sr-only content should be fully traversable.
- Use a screen reader (VoiceOver on Mac, NVDA on Windows) and navigate the page. You should hear the full narrative.
- `curl -s https://yoursite.com/ | wc -w` — the word count should reflect the sr-only content, not just the visible page.
