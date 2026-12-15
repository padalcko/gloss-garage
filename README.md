# Gloss Garage

Static Polish/Russian/English PDR site: https://gg-pdr.pl/.

## How to add a new PDR realization

1. Confirm the vehicle, damaged panel, repair method and outcome; use authentic photos.
2. Optimize photos with `scripts/optimize-case-images.py ORIGINALS --manifest MANIFEST.json` (Pillow required). The JSON manifest maps a descriptive case slug to ordered original filenames. The pipeline creates descriptive WebP filenames and responsive sizes.
3. Append each new case to `scripts/cases-content.json` with factual PL/RU/EN copy, damage descriptions and photo alts. Add `published` only when the publication date is verified, and `modified` when the material is actually updated (ISO dates: `YYYY-MM-DD`). The generator uses these fields for visible dates and structured data. Cases sort by confirmed publication date, newest first; undated cases follow dated cases. Card titles use `car` (or a localized `card_model` for names such as Mercedes-Benz Klasy V), while descriptions use the localized `damage` field. The author block and responsive card layout are shared across all cases.
4. Run `python3 scripts/build-site.py`. It creates case HTML/metadata/schema, cards, homepage evidence links, Markdown, llms and sitemap entries.
5. The production build already invokes the current AI/SEO validator and refreshes `dist/`. The legacy `check-cases.py` is not part of this build and requires modernization before use. Review before any commit, push or deployment.

Detailed architecture, image manifest example, file ownership and validation limits: [docs/ai-search-architecture.md](docs/ai-search-architecture.md).

The build uses Python's standard library; image optimization and case-image validation need Pillow. AI documents are generated supplements. HTML remains canonical. Developer files are excluded from public delivery by Netlify rules in `_redirects`; local `http.server` does not apply those rules.

English locale: `/en/`, `/en/case-studies/`, `/en/pricing/`, `/en/blog/`, `/en/about/`, `/en/contact/`, `/en/privacy-policy/`. Case identifiers are shared across languages; blog routes use localized slugs. Keep all three locale records in the JSON content sources. See [English integration notes](docs/english-integration.md).
