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
