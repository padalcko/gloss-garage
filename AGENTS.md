# AGENTS.md — Gloss Garage

## Project identity

Website: https://gg-pdr.pl/

Brand: Gloss Garage.

Languages: Polish, Russian and English.

Architecture: existing static website, mobile-first.

Use the existing project architecture, shared components and generation scripts.

Do not introduce a new framework or CMS without explicit authorization.

## Mandatory case study templates

The following pages are the canonical structural and visual references for every new PDR case study:

- /realizacje/mercedes-benz-eqs-pdr-wroclaw/
- /ru/realizacje/mercedes-benz-eqs-pdr-wroclaw/

All new case studies must be generated using the existing shared template and centralized case data source.

No alternative case study layouts are permitted.

The existing case listing and its shared card component are mandatory references for all new case cards.

The approved homepage compact case cards must use the same underlying data and consistent visual rules.

## Mandatory case study content

Every new case study must include:

- Correct vehicle manufacturer and model.
- Confirmed damage location.
- Confirmed damage description.
- Repair method.
- Confirmed repair result.
- Repair location.
- Actual repair duration when provided.
- Actual repair price when provided.
- Publication date when confirmed.
- Original photographs.
- Standard technician information.
- Standard CTA.
- Polish, Russian and English versions.
- Localized metadata.
- Canonical URLs.
- Reciprocal hreflang.
- Structured data.
- Markdown representation.
- Sitemap integration.
- AI catalog integration.
- llms.txt and llms-full.txt integration.

Never invent missing information.

## Technician identity

Polish:

Serhii Zadorozhnii

Mistrz PDR

Russian:

Serhii Zadorozhnii

Мастер PDR

Use the same identity across all case studies, blog articles and structured data.

Do not invent qualifications, certificates, professional experience or biography.

## Case card consistency

All case cards must follow the approved shared design.

Maintain consistent:

- Image aspect ratio.
- Card height.
- Typography.
- Content spacing.
- Date placement.
- Repair duration placement.
- Price placement.
- CTA placement.
- Responsive behavior.

Do not create unique styles for individual cards.

The homepage must automatically display exactly four latest published case studies.

The main case listing must preserve the established publication order.

## Blog rules

All articles must use the approved shared blog template.

The first approved article about PDR pricing is the initial reference template.

Every article must have:

- Polish, Russian and English versions.
- Real author information.
- Confirmed publication date.
- Unique localized metadata.
- Semantic heading hierarchy.
- Relevant internal links.
- Standard CTA.
- Structured data.
- Markdown representation.
- AI catalog integration.
- Sitemap integration.

FAQ structured data must match visible content.

Do not generate fake reviews, statistics, credentials or unsupported technical claims.

Do not create irrelevant automotive content outside the project's approved subject areas.

## Image rules

Use authentic photographs supplied by the user or already present in the repository.

Optimize photographs for web delivery.

Use WebP and the existing image pipeline.

Preserve:

- Vehicle geometry.
- Paint color.
- Vehicle logos.
- Actual damage.
- Actual repair results.

Never digitally remove dents from before photographs.

Never generate fake repair results.

Never invent before/after status.

Use meaningful localized ALT attributes.

Do not use unrelated keywords in ALT attributes.

## Pricing rules

Approved starting prices:

- PDR: from 100 PLN.
- Paint polishing: from 900 PLN.
- Interior cleaning: from 500 PLN.

Starting prices are not fixed quotes.

Actual completed repair prices must remain separate from starting service prices.

Do not add headlight restoration as a standalone service without explicit authorization.

Do not invent promotions, discounts, packages or guarantees.

## Design rules

Follow DESIGN_SYSTEM.md.

Preserve the approved brand identity.

Do not introduce new colors, fonts, button styles, badges or layouts without explicit authorization.

Use shared components.

Maintain mobile-first responsive behavior.

Do not modify the header or footer unless the user explicitly requests such changes.

The footer must remain unchanged during ordinary content integration.

The header must not contain social media icons.

Preserve the approved mobile contact panel and existing footer social links.

- All section-level CTA buttons must be horizontally centered.
- All case cards must use identical localized CTA labels.
- Repair duration and price values must be aligned horizontally.
- Homepage latest cases must contain exactly four compact cards in one desktop row.
- A single blog card must remain compact and centered.
- Analytics settings must be placed directly below the footer copyright.
- Standalone analytics settings sections are prohibited.

## Language rules

Every public content page must have Polish, Russian and English versions unless the user explicitly states otherwise.

Language switching must lead to the corresponding translated page.

Do not redirect translated detail pages to the homepage when a corresponding translation exists.

Do not invent untranslated routes.

## SEO, GEO and AEO

Every relevant page must include:

- Correct localized title.
- Meta description.
- Canonical.
- Reciprocal hreflang.
- Open Graph.
- Appropriate structured data.
- Internal links.
- Semantic HTML.
- Direct answers where relevant.
- Accurate factual information.

Maintain:

- sitemap.xml.
- robots.txt.
- llms.txt.
- llms-full.txt.
- ai-catalog.json.
- Existing AI Markdown resources.

All AI resources must remain synchronized with published content.

HTML is the primary public content source.

Keep technical routes, repair facts and generated AI resources synchronized from their existing route and content sources. Serve every generated Markdown file, including nested `index.md`, with `X-Robots-Tag: noindex, follow`; set an HTTP canonical only when that Markdown represents a corresponding HTML page, using that route's individual canonical. Keep `/ai/*`, `llms.txt`, `llms-full.txt` and `ai-catalog.json` available to crawlers and do not block them in `robots.txt`. Use only confirmed repair prices, durations and locations; keep unknown values null and omit them from visible output. Keep HTML, JSON-LD and the AI catalog factually aligned.

Do not present unofficial AI conventions as guaranteed ranking mechanisms.

## Execution policy

Read the existing implementation before modifying it.

Use existing templates, data sources and generation scripts.

Make only changes explicitly required by the current task.

Do not perform unrelated refactoring.

Do not create unnecessary reports, audit documents or temporary files.

Do not perform redundant source verification.

Run only one standard project build when required.

Do not run additional audits, Lighthouse checks, external crawls or redundant builds unless explicitly requested.

Do not commit, push or deploy without explicit instruction.

If required information is missing, do not invent it.

Report material blockers and discrepancies concisely.

The user's current explicit instructions override these rules only within the authorized scope of the current task.

Consistency is mandatory.

Unrequested redesign is prohibited.
