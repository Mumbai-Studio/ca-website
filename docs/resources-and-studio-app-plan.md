# Resources section and studio app: plan (agreed 3 December 2026, build starts 4 December)

## What Mujib asked for
1. A Resources section on collaborativearchitecture.com, behind sign-in, that the studio updates itself without the host team.
2. A prototype studio application (installable as a PWA on phones and computers, no app store) with three areas:
   - Clients: shared resources (capability statement, client onboarding forms and similar).
   - Office (staff only): schedules, travel schedules, travel expense log.
   - Projects: project control and monitoring.
Mujib will send a broader framework first; review it and suggest improvements before building.

## Decisions so far
- Client resources are general: every approved client sees the same library (no private folders for now).
- Access is time-limited: staff set an end date per person (for example 30 days, 90 days, until a date) and can extend it. Sign-in sessions also expire on each device, and download links work for a few minutes only.
- The public website stays static and keeps its speed and animations. Only /resources/ becomes dynamic.
- Folder name for website form mail everywhere: "Website mails".

## Proposed build (confirm against the Cloudflare plan before building)
- /resources/ on the main domain is served by Cloudflare, not the host: a Cloudflare Worker (the program), R2 (file storage), D1 (small database), Cloudflare Access (sign-in: staff with Google, clients with a one-time email code).
- Files never sit on the website host or near the api/ secrets.
- Staff editors get a manage screen: add, replace, remove documents; add people with an access end date; every change logged.
- Content changes go live immediately. Design and feature changes: drafted, reviewed by Mujib on desktop and mobile, then deployed to Cloudflare directly; earlier versions kept for one-step rollback.
- The studio app (Office, Projects) later sits on its own subdomain (app.collaborativearchitecture.com) behind the same sign-in; office data is never visible to clients.
- Only host change needed: an optional "Client sign-in" link in the footer.

## Benchmark notes (checked 3 December 2026)
- MVRDV and Zaha Hadid Architects: no client sign-in on their websites. MVRDV runs an open Press Room (pressroom.mvrdv.com) with project downloads and usage terms; ZHA's site is an archive with visitor "starred items".
- Foster + Partners and Diller Scofidio + Renfro: no client portal found (their sites could not be opened directly).
- Large practices run client and project work on separate project extranets (Aconex, Newforma, Asite, branded SharePoint) and staff-only intranets (Gensler Design Labs Portal; Perkins Eastman ORCHARD).

## Still to collect from the studio
- Mujib's framework for the app.
- The first documents for Resources (capability statement, onboarding forms, others).
- Who the editors are (upload and manage access) and who only views.

## Open items from 3 December (website emails)
- Host to upload CA-website-patch-2026-12-03-sender2.zip (replaces sender1) and run the mail check with send=all.
- Studio to create an app password for vendors@ and send it to the host.
- vendors@ "Website mails" filter: needs the Google identity check, or import Gmail-filter-vendors-Website-mails.xml from the STUDIO ONLY folder.
