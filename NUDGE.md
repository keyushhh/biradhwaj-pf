# Biradhwaj's Nudge portfolio

Run `npm run dev` for the local site, `npm run build` for `dist/`, and `npm run preview` to inspect the production build. This is a local mirror of the published Nudge HTML and compiled Framer runtime, with Biradhwaj's content. The original layout, fonts, responsive variants, and animations are retained.

## Content and routes

`content/portfolio.json` contains the four project narratives and eight original journal articles. Run `npm run content` after editing it. The compiler updates static HTML, Framer handover caches, CMS records, images, metadata, and indexed slugs together.

- Main pages: `/`, `/about`, `/case-study`, `/services`, `/contact`, `/journal`, `/playground`.
- Projects: `/case-study/gridpe`, `/case-study/esim-crm`, `/case-study/system-studio`, `/case-study/design-system`.
- Article slugs are defined in `content/portfolio.json`.
- `content/redirects.json` records legacy URL redirects. Static redirect documents support directory-index hosting; `vercel.json` supplies permanent redirects on Vercel. The demo careers URL redirects to About.

Project scope and profile copy are based on the owner's Vercel and Framer portfolios. Grid.Pe is a fintech prototype/product concept, as confirmed by the owner. The articles are original editorial writing requested by the owner; they do not claim client research or measured project results. Unsupported template metrics, project dates, team sizes, and employer stories have been removed from the displayed pages.

`reference/content-baseline/` preserves the personalized publication before the editorial rewrite, allowing deterministic recompilation. `scripts/mirror-nudge.py` refreshes the source, applies `scripts/personalize-nudge.py`, resets that baseline, and runs `scripts/compile-content.py`. Do not edit the binary CMS files: the adapter preserves their byte offsets and re-sorts decoded indexes after changing slugs.

## Personal details and media

Email: `biradhwajsenapati@gmail.com`. Phone: `+918787311620`. Location and clock: Bengaluru / Asia/Kolkata. Work imagery and the portrait come from `public/assets/work/`. Grid.Pe retains its requested 55% horizontal image position. The résumé control downloads `public/downloads/Biradhwaj-Senapati-Resume.pdf`, copied from the supplied PDF. The template purchase button is hidden.

## Contact delivery

The original two-step interface submits to FormSubmit using the endpoint in `public/nudge-config.js`. The first real submission triggers an activation email; confirm it to enable delivery. Browser tests mock delivery and do not send email. `public/nudge-contact.js` handles success and failure states.

## Verification

- `node scripts/verify-content.mjs`: all 19 pages at desktop/mobile widths, corrected content, images, client navigation, and legacy redirects.
- `node scripts/check-portfolio-actions.mjs`: About anchor navigation and byte-identical résumé download.
- `node scripts/check-interactions.mjs`: navigation and mocked contact delivery.

Browser checks require Playwright and Chromium. Source files and generated route documents remain local; these changes do not deploy the site. Framer's published runtime may request its editor integration externally.

## Project galleries

Each project has distinct gallery imagery specified in `content/portfolio.json`, including source URLs, descriptive alt text, and intrinsic dimensions. Grid.Pe, eSIM CRM, and Design System use original panels from the owner’s matching Behance projects. System Studio uses six screenshots of the live workbench, approved by the owner. Gallery panels use `object-fit: contain` within the original animated frames so no UI or diagram is cropped. Cover images and thumbnails remain separate.
