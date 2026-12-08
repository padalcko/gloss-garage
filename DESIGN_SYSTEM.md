# Gloss Garage design system

## Identity and type

The existing GG wordmark and Inter typeface are shared across PL and RU. Inter weights are 400, 500, 700, 800 and 900. The palette uses red `#e30613`, black `#070707`, dark `#111111`, white `#ffffff`, text `#111827`, muted text `#64748b`, light backgrounds `#f4f6f8` and dividers `#e5e7eb`.

Headings use weight 900, uppercase presentation and tight tracking. Case H1 scales from 30 px to 56 px with a 1.1 line height. Home section H2 scales from 34 px to 56 px. Case copy H2 scales from 26 px to 38 px with a 1.2 line height. Article H3 uses 19 px with a 1.4 line height. Shared case card titles are 20 px and editorial card titles are 21 px. Article body uses the browser's 16 px base with a 1.75 line height. Case gallery captions are 14 px with a 1.6 line height.

## Layout and buttons

The container is up to 1180 px wide, with 14 px side gutters through 620 px and 16 px thereafter. Responsive layout steps begin at 621 px and 981 px. Case sections use 48, 72 and 96 px of vertical padding at these steps. The homepage collection and editorial grids have 18 px gaps.

Primary CTAs use the existing red button. Catalog CTAs use black and secondary actions use the existing outline button. The black button defaults to 16 × 30 px padding. Red and outline buttons default to 18 × 34 px padding. Navigation controls have a minimum 44 px hit area. Primary content CTAs are at least 48 px high. Collection CTAs are centered below their cards with 24 px spacing on mobile and tablet and 32 px on desktop. Interactive elements expose a visible keyboard focus outline.

## Shared header and hero

The header is sticky and 64 px high on mobile and tablet, 82 px on desktop. Desktop presents the logo, navigation, language disclosure and phone. Mobile presents the logo, language disclosure and menu, with calling available through the existing bottom contact panel. The navigation uses a 2 px text-width underline for hover, focus and active state. Its 170 ms transition is suppressed for reduced motion. The dropdown and mobile panel overlay the page. Escape closes either and returns focus to its control. The header has no social icons.

The full-width hero uses a single photographic stage, 560–640 px high on desktop. The existing workshop photograph sits behind the copy, with right-aligned cropping and a horizontal gradient fading from black to transparent. The left-aligned text uses the centered site container, a maximum width of 600 px and vertical centering. The H1 has two sentence-case lines at 32–58 px in weight 800 and a red PDR line at 24–38 px in weight 700. Desktop CTAs sit side by side, use their natural widths and are at least 52 px high. On mobile, text and CTAs precede the photograph, which fades in from black. Narrow screens stack the two buttons. The black information strip uses a centered three-column container and is 100 px high on desktop. The image retains responsive WebP, eager loading and high fetch priority.

## Case catalog and detail

The catalog and homepage share one compact card with a 4:3 image, small publication date, vehicle name, complete summary, duration, actual price, PDR text and black CTA. Homepage cards also show the city. Descriptions wrap naturally. Cards stretch equally per row, with the two repair values aligned on a common row and each CTA anchored at the bottom. Use “Zobacz realizację” in PL and “Посмотреть работу” in RU on every card. The homepage displays exactly four latest published cases in four desktop columns, two tablet columns or one mobile column.

Use the Mercedes-Benz EQS [PL](/realizacje/mercedes-benz-eqs-pdr-wroclaw/) and [RU](/ru/realizacje/mercedes-benz-eqs-pdr-wroclaw/) pages as the case detail reference. The order is breadcrumbs, heading and date, introduction, repair facts, gallery, editorial sections, author, CTA and related links. Keep the shared template for new cases.

## Blog and pricing

Article cards include an optional 16:9 image, heading, date, byline, description and link. On the homepage, up to four articles form a centered group. A single card is centered and retains the standard four-column desktop width. The reusable article template has breadcrumbs, H1, author and date, optional cover, copy, responsive table, visible FAQ and CTA with pricing and case links. The first pricing article is the reference.

Pricing uses a three-card desktop grid with localized starting prices in brand red. Tablet and mobile use two and one columns. Keep actual case costs separate from these starting prices.

## Footer, mobile contact and images

Reuse the existing footer and social links. Analytics settings sit directly below the footer copyright, inherit its typography and show an interaction cue on hover or keyboard focus. The existing mobile contact panel stays on public pages. Prefer authentic photos and WebP derivatives. Preserve vehicle geometry and damage, include meaningful localized ALT and image dimensions, and lazy-load noncritical photographs. Do not lazy-load the principal above-the-fold image.
