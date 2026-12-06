# Patch 2026-12-06-resources2: Resources with the private sign-in

Successor to resources1 (contains all of it). Built by `tools/resources-live/`:

    python3 build.py <draft dir> <out> <used.json>      public pages, /resources/access/ and its assets, api/resources.php
    python3 docs.py <pdf folder> <draft docs> <out>/private/_private/resources     documents, sheet pictures, manifest
    sh tests/setup.sh <test dir> <out> public && python3 tests/test_api.py <test dir> && python3 tests/test_ui.py <test dir> <shots>
    python3 pack2.py <out>                               notes, zip, and the separate config.php for the studio

- `server/resources.php`: sign-in, codes (hash only), sessions, documents, download tickets, register, notices, weekly report.
  Actions: state, check, tick, register, page, dl (GET); signin, signout, issue, end, ticket (POST, same-origin).
- `access.src.js`: the one page at /resources/access/ (hash routes). The protocol text is taken from the draft, with a first
  section saying what the system does and what is still done by hand.
- The studio password is never in the repository or the package. It goes in `_private/resources/config.php` on the server,
  from a file the studio fills in and gives to the host privately.
- Tests on 6 December 2026: server 59 of 59, browser 34 of 34 (desktop and phone), public pages unchanged from resources1.
- Not verified on the live server (not reachable from the build machine): PHP running the new program, the private folder
  being writable, mail delivery. The host's check `?a=check` and a first test code cover these.
- Not built: Roles screen, document upload screen, malware scanning, issuer confirmation by email; menu, Home, sitemap and
  llms entries (need the live site's files).
