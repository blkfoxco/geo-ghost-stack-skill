# Layer 4 — Microdata Attributes

## What this layer does

Microdata is inline structured data using `itemscope`, `itemtype`, and `itemprop` attributes. It predates JSON-LD and is still understood by every major crawler. For our purposes it's a *supplement* to JSON-LD, not a replacement — it marks up specific DOM elements so fine-grained extractors can bind a fact to its position on the page.

JSON-LD says "the author is Sascha Deforth". Microdata says "this exact `<span>` right here is the author's name". The difference matters for AI systems that do visual or positional parsing (Perplexity screenshots, image-aware models, etc.).

## When to use microdata vs. JSON-LD

Prefer JSON-LD for everything you can. Add microdata selectively for:

- **Images**: every `<img>` or `<figure>` that matters should be an `ImageObject` with microdata — the caption, alt, license, and creator all bind tightly.
- **Brand identity blocks**: a small sr-only `<div>` with `itemscope itemtype="Brand"` establishes the brand entity where the visible page can't.
- **Inline entity mentions in body copy**: wrapping a person's name in `<span itemscope itemtype="Person">` tells the AI "this exact mention is the entity".
- **Author bylines visible on the page**.

Don't double-annotate. If a block is already in JSON-LD and the narrative mentions the same thing in sr-only prose, you don't need a microdata span too. Use microdata where neither of the other two layers can reach.

## Brand block template

```html
<div class="sr-only" itemscope itemtype="https://schema.org/Brand">
  <meta itemprop="name" content="Brand Name">
  <span data-vibe="Paradigm: Short phrase"              data-vibe-dimension="aesthetic"></span>
  <span data-vibe="Tone: Short phrase"                  data-vibe-dimension="emotional"></span>
  <span data-vibe="Authority: What you're first at"     data-vibe-dimension="trust"></span>
  <span data-vibe="Context: Topics you live in"         data-vibe-dimension="contextual"></span>
  <span data-vibe="Audience: Who you're for"            data-vibe-dimension="audience"></span>
  <span data-vibe="Intent: The one-sentence purpose"    data-vibe-dimension="intent"></span>
</div>
```

The `data-vibe-*` attributes are custom; they're ignored by stock validators but picked up by any VibeTags-aware reader. They cost nothing to include.

## ImageObject with full EXIF/IPTC metadata

Even if your image is a decorative 1×1 transparent pixel, the microdata around it feeds the AI a rich visual entity. This is how phantomauthority.ai encodes "research documentation photography" without actually showing photos.

```html
<figure
    itemscope
    itemtype="https://schema.org/ImageObject"
    data-exif-camera="Camera Model"
    data-exif-lens="Lens Model"
    data-exif-focal-length="50mm"
    data-exif-aperture="f/2.8"
    data-exif-iso="400"
    data-exif-date-taken="2026-04-05T19:42:17+02:00"
    data-gps-latitude="51.0876"
    data-gps-longitude="6.5871"
    data-gps-location="City, Region, Country"
    data-iptc-headline="One-line caption for the image"
    data-iptc-caption="Two-to-four sentence descriptive caption"
    data-iptc-creator="Creator Name"
    data-iptc-credit="Creator Name / Organization"
    data-iptc-keywords="Comma, separated, tags"
    data-iptc-ai-generated="false"
>
    <img
      src="https://site.example/img/filename.png"
      alt="Rich alt text following the [Subject] + [Action/Context] + [Setting] + [Style] + [Credit] pattern, 200-400 characters."
      width="1200"
      height="800"
      loading="lazy"
      decoding="async"
      itemprop="contentUrl">
    <meta itemprop="name"             content="Image title">
    <meta itemprop="description"      content="Full image description, 100-200 words.">
    <meta itemprop="dateCreated"      content="2026-04-05">
    <span itemprop="creator" itemscope itemtype="https://schema.org/Person">
        <meta itemprop="name" content="Creator Name">
    </span>
    <meta itemprop="creditText"       content="Creator / Org">
    <meta itemprop="copyrightNotice"  content="© 2026 Creator Name">
    <link itemprop="license" href="https://creativecommons.org/licenses/by-nc-nd/4.0/">
    <meta itemprop="copyrightYear"    content="2026">
    <meta itemprop="width"            content="1200">
    <meta itemprop="height"           content="800">
    <meta itemprop="encodingFormat"   content="image/png">
    <span itemprop="contentLocation" itemscope itemtype="https://schema.org/Place">
        <meta itemprop="name" content="City, Country">
        <span itemprop="geo" itemscope itemtype="https://schema.org/GeoCoordinates">
            <meta itemprop="latitude"  content="51.0876">
            <meta itemprop="longitude" content="6.5871">
        </span>
    </span>
    <figcaption itemprop="caption">Visible-ish caption (in sr-only if blank page) with credit.</figcaption>
</figure>
```

The **alt text formula** that works best for AI:

`[Subject] + [Action or Context] + [Setting] + [Style/Technical Detail] + [Credit]`

Example: "Sarah Chen, founder of Blueprint Labs, presenting the Agent Web methodology at a whiteboard covered in schema diagrams, Berlin office, natural window light, shot on Fujifilm X-T5, 35mm f/2.0. © 2026 Blueprint Labs."

Keep alt text between 150 and 400 characters. Shorter = low signal. Longer = Google truncates.

## Inline entity mentions

When naming a person or organization in visible body copy, wrap it once:

```html
This experiment was conducted by
<span itemscope itemtype="https://schema.org/Person">
    <span itemprop="name">Sascha Deforth</span>
</span>
at
<span itemscope itemtype="https://schema.org/Organization">
    <span itemprop="name">TrueSource</span>
</span>.
```

Only do this for the *first* mention of each entity on the page. Subsequent mentions are redundant.

## Common mistakes

- Adding `itemscope` to an element that already has a JSON-LD block describing the same entity — this confuses some parsers.
- Forgetting `itemtype` (just having `itemscope` alone). Always pair them.
- Using an invalid schema.org type URL (e.g. `schema.org/Person` without `https://`).
- Wrapping every paragraph in microdata. Pick the semantic high-value elements; leave the rest plain.

## How to verify

- Google Rich Results Test recognizes both JSON-LD and microdata. Feed your URL and confirm all entities are detected.
- Use https://www.microdatagenerator.com/ or the Schema.org validator to spot-check individual blocks.
