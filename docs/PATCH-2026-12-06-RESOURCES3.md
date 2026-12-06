# Patch 2026-12-06-resources3: the Resources section, complete (supersedes resources1 and resources2)

    python3 build.py <draft dir> <out> <used.json>
    python3 docs.py <pdf folder> <draft docs> <out>/private/_private/resources
    python3 site_patch.py <last full package>/upload <out> 2026-12-06-resources3
    sh tests/setup.sh <test dir> <out> public && python3 tests/test_api.py <test dir> && python3 tests/test_ui.py <test dir> <shots>
    python3 pack3.py <out> <last full package>

- Studio Resources (decision of 6 December): the studio signs in, issues access codes, and has its own documents for the team
  (none yet). No register, roles, protocol or upload page; `register` and `end` were removed from the server program.
  Documents are added or replaced by a patch.
- `site_patch.py` works on the files of the last full package (press1, 1 December): one menu line in each of 86 pages, Home's
  "Go to" list in the page and in site-7 (new file name, new loader name), sitemap.xml, llms.txt, llms-full.txt, version.txt.
- The baseline package lacks five unchanged script files, so the live pages cannot run locally; the menu and the list were
  measured and pictured with the menu opened by hand (tests/test_site.py). On 1280 x 720 the menu's last small links move
  below the edge (the menu already scrolled there).
- Tests on 6 December 2026: server 59 of 59, browser 30 of 30. Not verified on the live server: PHP running the program, the
  closed folder being writable, mail delivery, and that the live pages are the press1 pages.
