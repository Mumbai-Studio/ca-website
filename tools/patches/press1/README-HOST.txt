Collaborative Architecture website, patch 2026-12-01-press1: on the Media Hub, "Request the press kit" now writes to
publications@collaborativearchitecture.com. It includes everything in patch 2026-11-30-explore1, which is live.

SHORT VERSION, for a server that already shows version 2026-11-30-explore1 (checked on 1 December 2026):
  A. Upload the CONTENTS of the folder "upload" over the site, as before (step 1 below). Only four files differ from what
     is live: news/index.html, news/press/index.html, and two new files in assets/ (site-7 and load, under new names). Every other page changes
     only in the address of the script loader. The server files (.htaccess and the rest) are the same as live.
  B. Purge Cloudflare (step 6).
  C. Check: https://collaborativearchitecture.com/version.txt shows version 2026-12-01-press1. On
     https://collaborativearchitecture.com/news/press/ the button "Request the press kit" opens an email addressed to
     publications@collaborativearchitecture.com.

STILL OPEN IN CLOUDFLARE (found on the live site on 1 December 2026; none of these is in the files, all are settings):
  1. Pages are not cached at Cloudflare's edge. Every page answers "cf-cache-status: DYNAMIC" and takes about 0.44 seconds to
     start arriving, while the cached files (scripts, styles, pictures) take about 0.12 seconds. Adding the cache rule of
     step 9 below is the largest speed gain still available: it brings every page to the speed of the cached files.
     After adding it, open a page twice: the second answer must read "cf-cache-status: HIT". Purge after every upload.
  2. Browser cache time. Caching > Configuration > Browser Cache TTL is set to 4 hours and overrides the site's own shorter
     times (the Design Snippet PDF answers "max-age=14400" where the site sends "max-age=0"). Set it to
     "Respect Existing Headers", so the quarter's Design Snippet PDF is never an old copy in a visitor's browser.
  3. site-config.js is still the long version (step 7 below). Minifying it is optional and small.
  Working as intended on 1 December 2026: the Cloudflare check (Turnstile) is enforced on the contact form and the newsletter
  form (a submission without it is refused); the private files (api/mail.php, api/mailchimp.php, api/security.php,
  api/config.php, _private/, .htaccess) answer 403; design-snippet/sets/ answers 410; the old addresses redirect; the feeds
  carry "noindex, follow"; the DNS has Google's MX, SPF and DKIM records and Mailchimp's DKIM records.

THE FULL STEPS, for the record and for a server that is behind explore1. This patch INCLUDES patches explore1, rotate1, forms1,
mail1, gsc1, ahrefs1, sectors1, seo4, seo3 and bing1: upload this one only. Patch 2026-11-27-newsletter1 (the studio's keys:
api/mailchimp.php and api/security.php) is separate and already in place.

1. Upload the CONTENTS of the folder "upload" to the site's web folder (for example public_html/), keeping the folders and
   overwriting the existing files. Besides the pages and assets it holds:
     .htaccess, _headers, _redirects   the server rules (.htaccess is a hidden file: in cPanel's File Manager turn on
                                       Settings > Show hidden files). They are the files now on the server with a few lines added;
                                       the security policy is unchanged.
     api/lib.php, api/subscribe.php, api/mail-check.php, api/mail.php, api/.htaccess   the forms' email (api/.htaccess is hidden too)
     design-snippet/sets/              a NEW folder: Sets 2 to 4 of the Design Snippet (step 4)
   Before you overwrite the top .htaccess: open the one on the server. If it has a block that begins
     # php -- BEGIN cPanel-generated handler, do not edit
   copy that block, from BEGIN to END, to the end of the new .htaccess, or set the PHP version again in cPanel > MultiPHP Manager
   after the upload.
   README-HOST.txt, DELETE.txt, indexnow-urls.txt and nginx.conf are not for the web folder.

2. Do not replace api/config.php, api/mailchimp.php, api/security.php (newsletter1 brings the last two), the _private/ folder or
   site-config.js: they hold the studio's keys. One change is asked of you in site-config.js (step 7).

3. Email (from patch forms1). The forms' emails used to be handed to the server's own mail program and never reached the studio's Google
   mailboxes. From this patch they go out through Google.
   a) cPanel > Email > Email Routing: for collaborativearchitecture.com choose "Remote Mail Exchanger" and save.
   b) Mail that never arrived: the forms keep a copy of every message in _private/inquiries/ and _private/newsletter/ (one .jsonl
      file per month). Send those files privately to the studio (they hold visitors' names and emails). If cPanel > Email Accounts
      lists mailboxes such as enquiry@, studio@, vendors@, newsletter@ or press@ on this server, open them in webmail and forward
      their messages to the studio; tell the studio before deleting those local mailboxes.
   c) If the check in step 10 says "cannot connect to smtp.gmail.com", the server blocks outgoing mail ports: allow outgoing
      connections to smtp.gmail.com on ports 465 and 587 (WHM > Security Center > SMTP Restrictions, or the firewall's SMTP_BLOCK).

4. Design Snippet (new). The page https://collaborativearchitecture.com/design-snippet/ and its PDF now come in four sets, and the
   server shows one set per quarter at those same two addresses. Nothing has to be scheduled and nothing has to be done each
   quarter: lines in .htaccess choose the set from the server's date (mod_rewrite's TIME_YEAR and TIME_MON, which Apache and
   LiteSpeed both provide), in an order fixed for 2027 to 2036. Set 1 shows until 31 December 2026; the first change comes on
   1 January 2027, at midnight by the server's clock.
   a) design-snippet/index.html and design-snippet/Collaborative-Architecture-Design-Snippet.pdf are Set 1. The new folder
      design-snippet/sets/ holds Sets 2 to 4 (three pages, three PDFs). Upload it as it is and do not rename anything in it.
   b) The folder design-snippet/sets/ is closed on purpose: an address inside it answers 410 (the "not found" page), so that the
      coming sets cannot be read ahead of time. Only the page's and the PDF's own addresses reach it.
   c) Check that the server's date is right (cPanel > Server Information, or  date  in a terminal).
   d) Cloudflare: with the cache rule of step 9 (4 hours) a new set can take up to 4 hours to appear after a quarter begins.
      To show it at once, purge the two addresses on 1 January, 1 April, 1 July and 1 October. This is optional.
   e) If on 1 January 2027 the page still reads "Set 01" after a purge, the server is not applying the date lines: tell the
      studio. Nothing breaks in that case; Set 1 simply stays.

5. nginx servers only: replace the server's nginx.conf with the nginx.conf in this zip (set root, the certificate lines and the
   PHP socket as before), then run  nginx -t && systemctl reload nginx

6. In Cloudflare, purge the cache after the upload: Caching > Configuration > Purge Cache > Purge Everything.

7. site-config.js (from patch seo4, if not done yet): minify it in place without changing what it holds (keep a copy of the
   original), for example
     npx terser site-config.js --compress --format comments=false -o site-config.min.js
   check that the contact form and the newsletter form still send, then put it in place under the name site-config.js.

8. Cloudflare and AI search (from patch seo4, if not done yet): under Security > Bots (and AI Crawl Control, where the account has
   it), make sure "Block AI bots" is off and that GPTBot, OAI-SearchBot, ClaudeBot, PerplexityBot, Google-Extended, Applebot and
   Bingbot are allowed.

9. Cache the pages at Cloudflare's edge (from patch seo4, if not done yet). In Cloudflare add
     Caching > Cache Rules > Create rule
       When:  Hostname equals collaborativearchitecture.com
              AND URI Path does not start with /api/
              AND URI Path does not start with /admin
       Then:  Eligible for cache; Edge TTL: ignore cache-control header, 4 hours; Browser TTL: respect origin
              (keep "Serve stale content while revalidating" on)
   Do not cache /api/ (the forms). After every later upload, Purge Everything as in step 6.
   Check: open https://collaborativearchitecture.com/contact/ twice; the response header cf-cache-status reads HIT the second time.
   Then send the contact form once as a test, to confirm the forms still work.

10. Check:
   - https://collaborativearchitecture.com/version.txt shows: version 2026-12-01-press1
   - Design Snippet: https://collaborativearchitecture.com/design-snippet/ shows the tag "Set 01" beside "Careers . Mumbai | Riyadh"
     on its cover, and exercise 01.B is "The Sheet". The white bar at the top has no "Download PDF" button any more (on a
     laptop it reads Careers, Index; on a phone only the logo and name); "Download PDF" stays on the cover and as the red PDF
     button at the bottom right. That button downloads a 12-page PDF whose cover also reads "Set 01".
     https://collaborativearchitecture.com/design-snippet/sets/set-02.html must answer 410 (the "not found" page). If it shows
     a page, the new .htaccess is not in place. In a terminal:
       curl -sI https://collaborativearchitecture.com/design-snippet/Collaborative-Architecture-Design-Snippet.pdf | grep -i cache-control
     prints  cache-control: public, max-age=0, must-revalidate
   - Home page, new page: on https://collaborativearchitecture.com/ scroll down to the red page "Recognized internationally".
     The next page is white: a red box "Explore More Featured" (the words "More Featured" in red, blinking), then "or",
     "Go to" and nine red links: Studio, Work, Expertise, Awards, Research, Collaborative Logs, Newsletters, Studio Now,
     Contact. The box scrolls to the next project ("Architecture for collective memory"). Each link opens its page:
     Research opens /lab/, Collaborative Logs opens the LinkedIn newsletter in a new tab, Newsletters opens
     /lab/newsletters/ (the sign-up form) and Studio Now opens /news/.
   - Home page captions: open https://collaborativearchitecture.com/ in a new private window a few times. After the logo screen
     the large title is one of three: "Design beyond the brief", "Architecture is a collaborative act of discovery" or
     "Architecture collaborated and co-authored". Scroll down past the first screen and back to the top: another of the three
     comes in, settles and leaves like the first. A reload inside the same visit shows "Design beyond the brief"; that is intended.
   - Email (from patch forms1): open https://collaborativearchitecture.com/api/mail-check.php?key=KEY&send=all (the studio has KEY; it is check_key
     in api/mail.php). It lists how each form's email leaves the server and sends one short test email to enquiry@, studio@,
     vendors@ and newsletter@; each line must read "handed to the mail server". "AUTH ... answered 535" means an app password
     is wrong: tell the studio which mailbox. https://collaborativearchitecture.com/api/mail.php must answer 403.
   - Contact page: https://collaborativearchitecture.com/contact/ shows the form as before for Client, Consultants, Research and
     Vendors. With "Career" chosen, the form gives way to the careers note, with its Design-Snippet link, and the address
     studio@collaborativearchitecture.com as a link. On the Studio page, "Apply through the contact form" opens that view.
     Send one test inquiry (type Client) in a normal browser; the studio confirms it reached enquiry@.
   - The newsletter (once newsletter1 is up): https://collaborativearchitecture.com/lab/newsletters/ , a spare address, the
     Cloudflare box if it shows, Subscribe: "Thank you. Please check your inbox and confirm your subscription."
   - The new rules (open each address in a browser; the address bar shows where it lands):
       https://collaborativearchitecture.com/news/press/feeds/press.xml   lands on /feeds/press.xml
       https://collaborativearchitecture.com/en/                          lands on the home page
       https://collaborativearchitecture.com/portfolio/                   lands on /work/
       https://collaborativearchitecture.com/wp-content/uploads/2020/12/2015-JUL-FX.pdf   opens the FX (UK) feature, July 2015,
                                                                          at /press/features/2015-07-fx-reflected-topography.pdf
       https://collaborativearchitecture.com/?s=test                      lands on the home page, without "?s=test"
   - The feeds carry a header for search engines. In a terminal:
       curl -sI https://collaborativearchitecture.com/feeds/news.xml | grep -i x-robots
     prints  x-robots-tag: noindex, follow   (a page such as https://collaborativearchitecture.com/work/ prints nothing).
   - Unchanged: https://collaborativearchitecture.com/elements/counters/ answers 410 (gone), https://collaborativearchitecture.com/abc/
     answers 404, https://collaborativearchitecture.com/portfolio-item/bamboo/ lands on /work/, and http://www. addresses still
     go to https://collaborativearchitecture.com/.
   - https://collaborativearchitecture.com/expertise/ shows the six disciplines as before and, below them, "Sectoral expertise"
     with six sectors: Workplace and Research, Residential, Civic and Cultural, Hospitality, Educational, Real Estate and
     Developers. Each opens its own page, for example https://collaborativearchitecture.com/expertise/hospitality/
   - The home page shows the same six sectors below the six disciplines in its Expertise block.
   - https://collaborativearchitecture.com/studio/ has "The practice in figures" and "Selected honors" above Key facts.
   - https://collaborativearchitecture.com/awards/ opens with 2026: The Iconic Gateway, shortlisted, and Project Alpha,
     longlisted, UltraTech IndiaNext Innovation Awards.
   - https://collaborativearchitecture.com/work/50th-cross-road/ : the walkthrough film plays (it is the studio's enhanced film).
   - On a phone, the logo at the top of every page is the same size as the logo in the footer, also after scrolling, and on the
     Design Snippet page it shows with the studio's name. On a laptop the header looks exactly as before.
   - https://collaborativearchitecture.com/BingSiteAuth.xml opens (status 200, no redirect, no security check in front of it).
     Keep this file on the site; a later full upload must not remove it.
   - Open the home page and one sector page with the browser console open (F12). They may not show a red error.
   - All the checks of patches seo4 and seo3 still apply.

11. Tell Bing and the other IndexNow search engines about the changed pages and addresses: submit the addresses in
    indexnow-urls.txt with the site's IndexNow key (the same way as at launch).

12. Optional, one day later: delete the unused files listed in DELETE.txt (a file in that list that is not on the server can be
    skipped). Keep the old 50th Cross Road films (vid/cross50-film.mp4 and the others without "-r2"): search engines have indexed
    their addresses, and links shared earlier may still point at them.

13. Reply to the studio that version 2026-12-01-press1 is live, with the result of the email check.


What press1 adds to explore1 (for the record).
- Media Hub: "Request the press kit" is addressed to publications@collaborativearchitecture.com (it was enquiry@). The script
  (site-7) and the script loader get new names; the HTML of /news/ and /news/press/ changes in that one address; the stylesheet and the server
  files are unchanged.

What explore1 adds to rotate1 (for the record).
- Home page: one new section, a white page between "Recognized internationally" and the next featured project, with the box
  "Explore More Featured" and nine links (the site's main pages, the LinkedIn newsletter and the newsletter sign-up). The home page's HTML gains that section and nothing else; the
  script (site-7), the stylesheet (site-1) and the script loader get new names; every other page differs only in those two
  addresses. The server files (.htaccess, _headers, _redirects, nginx.conf) are those of rotate1.

What rotate1 adds to forms1 (for the record).
- Design Snippet: four sets of six exercises (two per level), each with its page and its 12-page PDF in the same layout, with a
  slight change of colour and a "Set 0N" tag on the cover. Set 1 is the set that was live, with The Sheet in place of The Screen.
  The server shows one set per quarter at /design-snippet/ and at the PDF's address. No script was added to the page. The header
  no longer carries "Download PDF". The PDF is checked with the server on each download, so a browser never keeps last quarter's.
  The order, drawn once (no set twice in a row); after 2036, and on a server that ignores the date lines, Set 1 shows:
            Jan-Mar  Apr-Jun  Jul-Sep  Oct-Dec
    2027    Set 2   Set 4   Set 1   Set 3
    2028    Set 2   Set 3   Set 1   Set 4
    2029    Set 3   Set 4   Set 3   Set 4
    2030    Set 3   Set 1   Set 3   Set 1
    2031    Set 4   Set 1   Set 2   Set 4
    2032    Set 3   Set 1   Set 3   Set 4
    2033    Set 2   Set 3   Set 1   Set 4
    2034    Set 3   Set 4   Set 3   Set 1
    2035    Set 2   Set 1   Set 3   Set 2
    2036    Set 1   Set 2   Set 1   Set 2
  .htaccess (Apache, LiteSpeed) and nginx.conf carry the rule; it was tried on both with the clock set to 22 dates from 2026 to
  2040. _redirects and _headers (Netlify, Cloudflare Pages) cannot choose a file by the date: there Set 1 stays.
- Home page: three captions instead of one. One is drawn when the site is opened and again each time the visitor returns to the
  top of the home page. The page's stored HTML is unchanged ("Design beyond the brief"), as are the first paint and the loading
  measurements. Only the script (site-7), the stylesheet (site-1) and the script loader get new names; every page differs only in
  those two addresses.
- llms.txt describes the Design Snippet without naming the exercises; sitemap.xml carries the page's new date.

What forms1 adds to gsc1 (for the record).
- Email: every Contact form inquiry goes out through Google with an app password to its mailbox (Client, Consultants, Research:
  enquiry@; Career: studio@; Vendors: vendors@), and the newsletter notices to newsletter@ (press@). By default through press@,
  with the app password of patch newsletter1; a mailbox can send its own with its app password in api/mail.php. Port 587 is used
  when 465 is closed; a mailbox whose password fails sends through press@. A check page, api/mail-check.php, behind a key.
- Contact page: Career shows the careers note and studio@ instead of the form; the other types keep the form. Only the script
  (site-7), the stylesheet (site-1) and the script loader get new names; every page differs only in those two addresses.

What gsc1 adds to ahrefs1 (for the record). Server rules only; no page, script, style or picture changes.
- Feed addresses that an earlier page linked without the leading slash (/news/press/feeds/press.xml and the same for logs, news
  and projects) now move permanently (301) to /feeds/...; Search Console listed three of them as Not found.
- /en/ moves to the home page and /portfolio/ to /work/ (both were Not found or gone).
- Four press features that the old WordPress site kept under /wp-content/uploads/ move to the same features on this site:
  MGS Architecture, August 2020 (Designing Peace); Architecture + Design, February 2019; Inside Outside, July 2016 (interview
  with the principals); FX (UK), July 2015. The other old WordPress files stay gone (410).
- The old WordPress search: /search/... answers 410 (gone), and the home page with ?s=... moves to the home page without it.
- The RSS feeds (/feeds/) send "X-Robots-Tag: noindex, follow": feed readers and search engines still read them, but search
  engines do not list the feed files themselves as pages.
- .htaccess (Apache, LiteSpeed), _redirects and _headers (Netlify, Cloudflare Pages) and nginx.conf carry the same rules.

What ahrefs1 adds to sectors1 (for the record).
- Structured data: on the Awards and Peace Pavilion pages, the organizer of each Designing Peace exhibition is typed Organization,
  as schema.org requires (it said Museum). Ahrefs reported this as an error on those two pages.
- The logo on phones (up to 700 px wide): the header logo takes the footer logo's size and proportions, also when the bar turns
  solid on scroll, and the header bar grows from 72 px to 84 px to hold it. The Design Snippet page's header does the same. Tablets
  and laptops are unchanged.

What sectors1 adds to seo4 (for the record).
- Six sector pages under Expertise, at /expertise/workplace-and-research/, /expertise/residential/, /expertise/civic-and-cultural/,
  /expertise/hospitality/, /expertise/educational/ and /expertise/real-estate-and-developers/. Each has its introduction, its
  projects, four perspectives, the press on those projects and links to the other sectors. They are listed below the disciplines
  on the Expertise page and on the home page; the disciplines and their wording are unchanged.
- Studio: the practice in figures (2004, 2 studios, 6 disciplines, 60 awards, 30 international, 150+ publications) and selected
  honors, above Key facts.
- Awards, The Iconic Gateway and Project Alpha: 2026, shortlisted and longlisted for the UltraTech IndiaNext Innovation Awards.
- The Barn: its area (510 m²), scope and sector in the fact panel.
- 50th Cross Road: the studio's enhanced walkthrough film and teaser replace the earlier encodes, under new file names ending in "-r2", so
  that browsers and Cloudflare do not keep serving the old films from their caches.
- The Measured City: a new picture for its card on the Civic and Cultural page.
- sitemap.xml, llms.txt, llms-full.txt and the Markdown copies list the new pages. Nothing else on the site changes: every other
  page differs only in the address of its script loader and stylesheet.
