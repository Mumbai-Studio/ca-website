# Live patch 2026-12-06-resources1: Resources and Collaborative Methods, as new files only

Source: Mujib's reviews of 5 and 6 December 2026 (draft R28 to R36, `docs/RESOURCES-DRAFT.md`) and his instruction of
6 December to make the patch for the host, with no change to the live site's animations or page speed.

## What it is

Two static pages, in the manner of `/design-snippet/`:

- `/resources/` (Resources) and `/resources/collaborative-methods/` (Collaborative Methods), each with a Markdown copy
  (`index.md`) for AI assistants.
- `assets/resources.<hash>.css` and `assets/resources.<hash>.js`, used by these two pages only.
- `img/resources/` (ten pictures) and `img/share/collaborative-methods.jpg` (1200 x 630).

17 files, about 1 MB. Every file is new: nothing live is replaced, so no existing page, script, animation or loading time
can change. The pages do not load the site's bundles and no other page loads theirs.

Built with `tools/resources-live/build.py` (markup from the reviewed draft's `cm.js`, the stylesheet pruned to the rules the
two pages use), checked with `check.py`, packed with `pack.py`.

## What is not in it, and why

- **The restricted areas.** The sign-in is not built. The review draft's sign-in opens with any email and code, so uploading
  it would publish the documents. On the Resources page the three areas are listed under "Restricted | By authorization" and
  are not links; "Contact the studio" goes to `/contact/`.
- **The menu and Home entries, sitemap.xml, llms.txt, llms-full.txt.** These are edits to live files. The full site of the last
  patch (explore1) was not in the workspace and the live site could not be reached from it, so they are left for a patch built
  on the live files, with the usual page-by-page comparison.

## Checks (local copy of the server rules: the live Content-Security-Policy, the same folder lookup)

- Desktop 1440, laptop 1280, tablet 820 and phone 390: no script error, no console warning, no Content-Security-Policy
  message, no failed request, no sideways scroll, one `h1` per page, every picture loads and has its `alt`.
- Layout shift 0 at load on all four sizes (the two main fonts are preloaded); at most 0.0014 with scrolling.
- First load: Resources 8 requests, about 200 KB; Collaborative Methods 10 to 14 requests, 280 to 590 KB, fonts included.
- No inline script and no inline event handler; one deferred script. The script parses (`node --check`).
- Without script the whole text is in the page, the contents list works as plain links, and the first slide and the first
  picture of each pathway show.
- Search: titles 38 and 50 characters, descriptions 153 and 154, canonical addresses without www, robots as the site's other
  pages, Open Graph picture, JSON-LD (WebPage, BreadcrumbList, Organization by the site's `#organization` id) parses.
- Links: only the site's live addresses (/, /work/, /expertise/, /studio/, /studio/#careers, /lab/, /lab/newsletters/,
  /awards/, /news/, /news/press/, /contact/), the two new pages, and the studio's LinkedIn and Instagram.
- Behavior: the header hides on the way down and returns on its own ground, as on the site; the menu opens and closes
  (button, backdrop, Escape); the rings turn on every size; the principles change every 15 seconds; the diagram highlight and
  the pathway pictures work.

Not checked: the pages on the live server itself, and the live site's own files. The host's note lists what to open after the
upload.
