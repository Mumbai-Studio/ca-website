# Resources section: draft for review (5 December 2026)

Status: draft only. Nothing here is on the live site or with the host. The review copy is the claude.ai artifact
"CA Resources: draft R18 for review". Its sign-in is a demonstration; the real sign-in, emails and reports are built
in Cloudflare (see `resources-and-studio-app-plan.md`) once the section is approved.

## Structure (from Mujib's sketch)
- Menu and Home "Go to": Resources after News / Studio Now, before Contact.
- Resources page: "How we build exceptional partnerships that advance design innovation" on white; on crimson, Public (Collaborative Methods) and
  Restricted | Private access (Client Resources, Consultant Resources, Studio Resources).
- Client Resources: Capability Statement, Project Enquiry Form (CA – CR – VOL I), Ethical Framework.
- Consultant Resources: two halves, each with its own sign-in.
  - Architect on Record / Resident Architect: CA – COLLAB – VOL I, Ethical Framework.
  - Consultants / Research Collaborators: CA – COLLAB – VOL II, Ethical Framework.
- Studio Resources: studio documents (to be supplied) and the access protocol (studio only).
- Lists: a document's title is the link (red on hover); Download is the only box.
- Documents open as their designed pages in the white half, cover first, with the crimson title panel kept.
- One title for the framework everywhere: "Ethical Framework for Project Engagement & Collaboration".

## Universal rules for documents on the web pages
- **No quote page on the web (5 December 2026).** The second page of the studio's documents, the crimson quote page
  ("Our projects evolve out of a meaningful convergence of people, places, culture, climate, ecology and economics."),
  is never shown when a document is displayed on a web page: the web view goes from the cover to the first content
  page. The quote page stays in every downloadable PDF and Word file. It applies to every document in Resources, now
  and in future uploads. (The capability statement has no such second page and is shown whole.)
- A document's title is the link and Download is the only box (see Structure).

## Access rules decided by Mujib (studio only, never on client-facing pages)
- The coordinator approves clients, architects on record and consultants; a principal approves Studio Resources.
- Sign-in is the registered email plus a system-generated access code, sent with the sign-in link.
- Access and code last 24 hours. Each further 24 hours needs a new authorization by the coordinator.
- A code that expires unused is replaced once, automatically, for 24 hours. After that a code is generated
  manually on a new authorization. This rule is internal and is not stated in the invitation.
- The invitation states the validity with the exact date and time.
- Requests go to enquiry@collaborativearchitecture.com.
- The coordinator gets an email at every sign-in.
- A download report goes to enquiry@ weekly (drafted as Monday 9:00 IST for the week before): per document, the
  number of downloads, and for each the email and the date and time.

## Document changes made with the draft
- CA – COLLAB – VOL I, clause 15.2: "UAE/Panama projects" is now "UAE/KSA projects". The copy in the
  ca-document-standard skill still has the old wording.
- Ethical Framework: built to the house standard (Draft R3); Applicability reads "... collaborators, and
  clients / project partners ...". Code "CA – ETHICS" and the Acknowledgement page are still to be confirmed.
- Project Enquiry Form (Draft R3): Mujib's handwritten review of Draft R1 applied; stand-alone document index;
  Website added to Contact Details; LOD stages in an appendix; every cell, box, tick box and line is fillable
  (the signature line stays a plain line).

## Open
- Project Enquiry Form: Procurement route has one option left; "Area-based (per sqm)" was read as an added fee basis.
- Collaborative Methods page (`cm.css`, `cm.js` in the artifact) was added in another session and is not in this folder.
- Studio Resources documents are still to be supplied.

## Files in `tools/resources-draft/`
- `page.html`, `build.py`: the review page. `build.py` writes `index.html` from `page.html`.
- `build_ethical_framework.py`, `build_project_enquiry_form.py`: build the two PDFs with the ca-document-standard
  skill's assets and scripts. Paths inside them are those of the session that made them.
- `ethical-framework-source.docx`: the studio's text for the framework.

## Changes of 5 and 6 December 2026 (draft R28 to R35)

Reviewed by Mujib on marked PDFs and in chat. Nothing here is live.

### Access rules (final, 5 December 2026; studio only)

- Anyone signed in to Studio Resources with a collaborativearchitecture.com email can authorize access and issue a code. The
  studio password is set on the server only and is never written in the site, this repository or any document.
- Each code is valid 24 hours. An unused code is replaced once, automatically; after that a code is issued by hand.
- The invitation goes to the person with a copy (Cc) to the team member who issued it: the code only, never a document.
- A separate notice goes to enquiry@ every time, with the code and the person's full details.
- The coordinator and a deputy, nominated by a principal, oversee access. A one-time confirmation to the issuer's own mailbox
  is recommended and not yet decided.
- Sign-in notice to enquiry@ on every sign-in; weekly download report; download security and corporate-network rules as in the
  protocol page.
- Studio Resources has an "Issue access code" screen (sample code and sample emails; nothing is sent from the draft).

### Ethical Framework (CA - ETHICS), draft R6

- No Acknowledgement page: the document is a commitment from the studio and is not signed by the reader.
- It closes with "Mujib Ahmed + Lalita Tharani, Principals and Co-founders, Collaborative Architecture · Mumbai · Riyadh".
- 12 pages; the web view shows 11 of them (the quote page is never shown on web pages).

### Collaborative Methods (public page; the only version)

Built in `cm.js` and `cm.css` from Mujib's two documents and four marked reviews (R1a, R1c and chat, 6 December).

- Red cover: title and tagline in white, and the ring diagram. The rings start turning from the inner ring outwards, 2 seconds
  apart, then turn back from the outer ring inwards; looped. The brief at the center is still. Runs on every device (driven by a
  timer; not switched off by the reduced-motion setting, by Mujib's instruction).
- Introduction: two paragraphs; the red panel with the static diagram, key and contents.
- Collaborative Ethos: opening paragraph, the statement on three lines in Archivo, the closing paragraph; on the right "4
  Principles", a carousel with arrows that changes every 15 seconds, loops, and grows under the pointer or a finger. Pictures
  are those of the Home page principles (The Souk, Urnes, BGRT Mumbai, Cascadia).
- Mapping: title on three lines, two equal paragraphs, the line diagram (hover or touch a line's name and the other line goes
  light grey), then the two pathways without outlines. Each pathway draws one of three pictures per visit, never the one shown
  last time: private (House of Cantilevers, Parallel House, Apartment by the Bay), corporate / public (Reflected Topography,
  MillerKnoll Experience Center, Stacked Tectonics).
- Names: "Spatial recall mapping" and "Material affinity".
- Closing page "Design beyond the brief". "Contact the studio" goes to the Contact page with the Mumbai studio chosen
  (`/contact/` with `data-studio="mumbai"`, as the footer's Mumbai Studio link).
- Removed on Mujib's instruction: the co-authorship page, the six stages, the household and organization mapping sections,
  the returning-clients list, the email addresses, and the full version that had been placed in Client Resources.
- `make_pdf.py` makes the review PDF from the page (one section per page).

### Going live

Not built. The restricted areas use a demonstration sign-in and must not be uploaded as they are. See the patch note of
6 December for what a live patch needs.
