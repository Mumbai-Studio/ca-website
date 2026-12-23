# Live patch 2026-12-23-sectors2: Cultural and Historical Assets, Real Estate Developments

On top of 2026-12-17-project3, the version live on 23 December 2026. Built by `tools/patches/make_patch_sectors2.py` and packed by
`tools/patches/pack_sectors2.py`. The data and template changes are mirrored in `src/ca-website.html` in this commit.

Source: Mujib's review of 23 December 2026 (drafts 1 to 4 of "Cultural Assets sector: draft for review") and his approval
("Yes to all"): the new sector above Real Estate, which stays last; his introduction, opening "The Studio approaches"; the
statement "Extending the significance of each place"; the projects Urnes Stave Heritage Center and Musi River Regeneration; the
map from historical_Assets.pdf as the thumbnail until the January upload; "Real Estate and Developers" shown as "Real Estate
Developments"; the Responsibility Matrix section renamed to match. All previous rules apply: nothing else changes, page speed
and animations included.

## Baseline

The live site cannot be fetched from the build machine, so its text files were collected in the studio's own browser on
23 December (199 files, version 2026-12-17-project3). The HTML Cloudflare serves carries additions of its own (agent search
meta tags, the challenge script, the email-protection comments removed), so the pages were taken from the project3 package,
which matches the served pages apart from those additions; every script, stylesheet and text file matched byte for byte.

## What changes

- `C.sectors` (site-3): the new sector before Real Estate, and the Real Estate sector's display name. Its address, search title
  and description stay.
- Sector page (site-7) and its Markdown copy (site-6): Perspectives and In the press appear only when the sector has some. The
  six existing sectors all have both, so their pages are unchanged by this.
- Size list: `img/sectors/cultural-and-historical-assets.webp` (1500 x 1000, widths [800]); the picture, its -800 copy and the
  loader's -w800 variant are in the patch.
- Loader: the four new bundle names; every page that runs the scripts names the new loader.
- Resources sign-in: the section's name in `api/resources.php`, the access script and the documents manifest. Internal keys
  (`c`, `pclient2c`, `pcons2c`, `rm-cua-arid`) are unchanged.

## How the pages were made

As in sectors1: every page was rendered with the live scripts and with the patched ones (same seed); only the differences were
carried onto the live files. Render timing (a slide's shown/done flags, an image's size once loaded) is left out of the
comparison. The sitemap's dates were set by earlier patches, so the new page's line was added by hand above Real Estate.

## Checks (23 December 2026)

- Every changed bundle differs from live only by the intended substitutions (token diff); `node --check` on all six; `php -l`.
- 79 pages differ from live only in the loader address; 8 pages (Home, Expertise, six sector pages) and the new page carry the
  content changes. The footer of each is identical to live (Privacy policy, Ethical framework, Sustainability framework).
- JSON-LD parses on every changed page; no broken internal links; no new stand-in image sizes.
- Browser test, desktop 1440 x 900 and phone 390 x 844, live and patched side by side: no script errors (Home's three 404s are
  films missing from the local copy, the same on live), no horizontal scroll.
- Navigation at 320, 390, 768, 1024, 1440 and 1920 px: open, refresh, jump link, project, back; no errors.
- Lighthouse on one local server: Home mobile, median of five, 0.89 live and 0.88 patched (blocking time 126 and 142 ms); Home
  desktop 0.87 to 0.89 live, 0.90 patched; Expertise 0.99 live, 0.98 to 1.00 patched. The new page: mobile 0.79 and 0.93 in two
  runs, desktop 0.94. Its largest element is the long introduction, which paints after the logo screen.
- Independent review of the zip: no defect in the site files; undo restores every live file byte for byte.
- Not checked: a real sign-in with a second key on the server; browsers other than Chrome.
