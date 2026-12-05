"""CA – CR – VOL I, Project Enquiry Form, Draft R3: Draft R1 with the principal's review marks and his notes of 5 December 2026."""
import sys, re, asyncio, pathlib, html as _h
K = sys.argv[1]; B = pathlib.Path('/home/claude/pef'); sys.path.insert(0, str(B))
import db_content as D
from db_content import H3, P, G, CB, FT, GT, TBL, BOX, sub, sec
src = open(K + '/examples/build_db.py').read()
src = src[:src.index('def body_page')].replace('sys.path.insert(0, "/home/claude/src")\nimport db_content as C\n', '').replace('B = pathlib.Path(sys.argv[1])\nTPL = pathlib.Path(sys.argv[2]).read_text()\nCODE = C.CODE\n', '')
TPL = (B / 'template.html').read_text(); CODE = "CA – CR – VOL I"
exec(src.replace('LIMIT = 990', 'LIMIT = 985'))
EXTRA_CSS += """
p.q{font-weight:600;margin:12px 0 6px}
p.it{font-style:italic;color:#3d3d42;margin:0 0 8px}
.cbi .nw{white-space:nowrap}
.cbi .fill{display:inline-block;width:56px;height:15px;border-bottom:1px solid var(--ink);vertical-align:bottom;margin-left:6px}
table.ft td.tk{text-align:center;width:9%;padding-left:0}
table.ft td.tk .cb{margin:3px auto 0;display:block}
footer.sig.fo{justify-content:flex-end}
.subm{border-top:1px solid var(--line);padding:22px 0 6px;margin-top:18px}
.subm h4{font-family:"Archivo",sans-serif;font-weight:800;font-stretch:62%;text-transform:uppercase;font-size:24px;line-height:.95;margin-bottom:18px}
.subm .field{max-width:320px}.subm .field .k{width:100px}
.nl{display:flex;gap:9px;margin:22px 0 20px;align-items:flex-start}
.lbl4{color:var(--crimson);margin:8px 0 6px}
"""
OTHER = '<span class="nw">Other (please specify)<span class="fill"></span></span>'
def CBG(items, label=None, cols=3, group=""):
    out = f'<div class="cbg" style="--c:{cols}">' + (f'<div class="mono gl">{label}</div>' if label else "") + '<div class="items">'
    for it in items:
        out += f'<div class="cbi">{CB(group + " " + (label or "") + " " + re.sub("<[^>]+>", "", it))}<span>{it}</span></div>'
    return out + "</div></div>"
def Q(t): return f'<p class="q">{t}</p>'
def IT(t): return f'<p class="it">{t}</p>'
def TICKS(head, rows, group):
    h = f'<th class="mono">{head[0]}</th>' + "".join(f'<th class="mono" style="width:9%;text-align:center;white-space:nowrap">{c}</th>' for c in head[1:4]) + f'<th class="mono" style="width:30%">{head[4]}</th>'
    b = "".join("<tr>" + D.PRE(r) + "".join(f'<td class="tk">{CB(group + " " + r + " " + c)}</td>' for c in head[1:4]) + '<td class="blank"></td></tr>' for r in rows)
    return f'<table class="ft grid"><tr>{h}</tr>{b}</table>'

S = [
 sec("Section 01", "1.0", "About You", sub("1.1", "Contact Details",
        FT(["Full name", "Designation / role", "Organisation", "Email", "Website", "Phone (with country code)", "City and country", "Postal address"], True),
        CBG(["Email", "Phone", "WhatsApp", "Video call", "In person"], "Preferred way to reach you", 5),
        FT(["Best days and times to reach you"], True),
        CBG(["Mumbai Studio", "Riyadh Studio", "Either"], "Studio you are writing to"),
        CBG(["The client", "The client’s representative", "Developer", "Project manager", "Architect / consultant", "Research collaborator", OTHER], "You are"))
     + sub("1.2", "Client &amp; Decision-making",
        FT(["Client name (if different from above)", "Client organisation"], True),
        CBG(["Private individual / family", "Developer", "Corporate", "Hospitality operator / brand", "Institution / not-for-profit", "Government / public body", "Other"], "Client type"),
        FT(["Who makes the final decision?", "Others involved in the decision (family, board, partners, advisers)"], True))
     + sub("1.3", "How You Found Us",
        CBG(["Referral", "Our website", "Instagram", "Publication or award", "A project of ours you visited", "Internet", "Talk, exhibition or event", OTHER], None, 4, "found"),
        FT(["Referred by / details"], True)), cont="Enquiry"),
 sec("Section 02", "2.0", "Your Project", sub("2.1", "What Are You Looking For?",
        BOX("Describe the project in your own words: what you want to build or change, for whom, and what success looks like", "Project description", 130),
        FT(["Project name / working title"], True))
     + sub("2.2", "Type &amp; Nature of Work",
        CBG(["Private residence / villa", "Apartment or residential tower", "Residential interiors", "Workplace / office", "Retail / experience centre", "Hospitality (hotel, restaurant, club)",
             "Civic / cultural / museum", "Education / research", "Masterplan / urban design", "Exhibition / installation", "Housing", OTHER], "Typology"),
        CBG(["New build", "Extension", "Renovation / refurbishment", "Interior fit-out", "Adaptive reuse", "Masterplan", "Feasibility study only"], "Nature of work", 4))
     + sub("2.3", "Site",
        FT(["Site address / location", "City and country", "Site area (m² or sq ft)", "Existing buildings on site (if any)", "Known development controls (FSI / FAR, height, setbacks)"], True),
        CBG(["Owned", "Under acquisition", "Leased", "Still being identified"], "Site status", 4),
        CBG(["Topographical survey", "Soil investigation", "Existing drawings", "Title / land documents", "Approvals to date", "None yet"], "Information available"))
     + sub("2.4", "Scale &amp; Programme",
        FT(["Built-up area / GFA (m² or sq ft)", "Floors, units, keys or seats (as relevant)"], True),
        BOX("Key spaces and requirements", "Key spaces and requirements", 110),
        CBG(["Idea / feasibility", "Site secured", "Brief in preparation", "Concept by others", "Approvals in hand", "Under construction"], "Where the project stands today")), newpage=False, cont="Enquiry"),
 sec("Section 03", "3.0", "Why Collaborative Architecture", sub("3.1", "Why Do You Want to Collaborate With Us?",
        BOX("What draws you to the studio and its way of working", "Why collaborate", 130))
     + sub("3.2", "Projects From Our Portfolio", P("A few projects from our portfolio that you liked, and why.") + GT(["Project", "What you liked, and why"], [], [34, None], 3))
     + sub("3.3", "Benchmark Projects", P("Other benchmark projects you like, by any architect or designer, and why.") + GT(["Project", "Architect / designer", "Location", "Why it matters to you"], [], [26, 22, 16, None], 4),
        G("Links and images can be sent with your email.", "Note"))
     + sub("3.4", "Aspirations &amp; Values",
        FT(["Three words that describe the project you imagine"], True),
        BOX("Priorities that matter most (for example climate, craft, heritage, community, speed, cost)", "Priorities", 110),
        CBG(["Not required", "LEED", "IGBC", "GRIHA", "Mostadam (KSA)", "WELL", "To be advised"], "Sustainability rating sought", 4)), cont="Enquiry"),
 sec("Section 04", "4.0", "Services You Need", sub("4.1", "Scope by Stage",
        IT("Stages per the RIBA Plan of Work 2020, with the AIA phase in brackets. (Please refer to the Appendix.)")
        + TICKS(["Stage", "Yes", "No", "Not sure", "Notes"], ["0–1 · Strategic definition and briefing (pre-design)", "2 · Concept design (schematic design)", "3 · Spatial coordination (design development)",
               "4 · Technical design (construction documents)", "5 · Manufacturing and construction (construction administration)", "6 · Handover (closeout)", "7 · Use (post-occupancy evaluation)"], "stage"))
     + sub("4.2", "Disciplines &amp; Role",
        CBG(["Architecture", "Interior architecture", "Façade design", "Masterplanning / urban design", "Design review"], "Disciplines"),
        CBG(["Lead design architect", "Design collaboration with another architect", "Design consultant / reviewer", "Competition entry"], "Role you see for the studio"))
     + sub("4.3", "Project Team &amp; Procurement",
        IT("(In case you have hired part of the team)")
        + GT(["Role", "Firm / person", "Appointed / to be appointed"], [[r, None, None] for r in ["Project manager", "Structural engineer", "MEP engineer", "Quantity surveyor / cost consultant", "Landscape architect", "Local architect / Architect on Record", "Contractor"]], [30, 46, None], 1),
        CBG(["Traditional (design, tender, build)"], "Procurement route")), cont="Enquiry"),
 sec("Section 05", "5.0", "Timelines", sub("5.1", "Deliverables &amp; Completion",
        Q("What are the timelines for deliverables and project completion?")
        + GT(["Milestone", "Target date", "Fixed or flexible", "Notes"], [[r, None, None, None] for r in ["Architect appointed", "Concept design", "Authority submission", "Tender / contractor appointed", "Start on site", "Completion / handover", "Opening / occupation"]], [34, 18, 18, None]),
        BOX("What drives these dates (a launch, lease, financing, season or event)?", "What drives these dates", 120)), cont="Enquiry"),
 sec("Section 06", "6.0", "Budget &amp; Fee", sub("6.1", "Project Budget",
        P("Knowing the budget and fee you have set aside helps us propose a scope that fits. Figures are treated in confidence.")
        + CBG(["₹ (INR)", "SAR", "USD", "Other"], "Currency", 4),
        Q("What is the budget you have allocated for the project?") + FT(["Total project budget", "Construction", "Interiors, FF&amp;E and equipment", "Contingency"], True),
        CBG(["Land", "Approvals and statutory fees", "Consultants’ fees", "Taxes"], "The total includes", 4),
        CBG(["Approved", "Indicative", "Still to be set"], "Budget status"))
     + sub("6.2", "Professional Fee",
        Q("What is the fee for the architect that you have allocated and budgeted?") + FT(["Architect’s fee allocated (amount, or % of construction cost)", "Other consultants’ fees (if budgeted separately)"], True),
        CBG(["Lump sum", "% of construction cost", "Area-based (per sqm)", "Time-based", "Not decided"], "Fee basis", 3),
        Q("Would you like us to come back to you for a discussion if the fee allocated is lower than the baseline, with the goal of meeting the professional fee structure of Collaborative Architecture?")
        + CBG(["Yes, please come back for a discussion", "No"], None, 2, "fee discussion")), cont="Enquiry"),
 sec("Section 07", "7.0", "Next Steps", sub("7.1", "Supporting Documents",
        CBG(["Site plan or survey", "Site photographs", "Brief or area programme", "Reference images", "Existing drawings", "Budget or feasibility study", "Other"], "Sent with this form"))
     + sub("7.2", "Preferred Next Step",
        CBG(["Phone or video call", "Meeting at the Mumbai studio", "Meeting at the Riyadh studio", "Site visit", "Fee proposal"], None, 3, "next step"),
        FT(["Suggested dates / availability"], True))
     + sub("7.3", "Anything Else", BOX("Anything else you would like us to know", "Anything else", 150)), cont="Enquiry"),
 sec("Appendix", "A", "Reference Stages", sub("A.1", "Level of Development (LOD) Stages",
        P("The stages in 4.1 follow the RIBA Plan of Work 2020, with the AIA phase in brackets. The Level of Development (LOD) stages below describe how far the design information is developed at each point.")
        + TBL(["LOD", "Stage", "Description"], [["LOD 100", "Concept Design", "Site analysis, design concepts, massing studies, preliminary floor plans, and area schedules."],
            ["LOD 200", "Schematic Design", "Refined plans, elevations, sections, preliminary materials, and basic building systems coordination."],
            ["LOD 300", "Design Development / Tender Stage", "Detailed architectural model, coordinated layouts, room data, dimensions, material specifications, and authority submission drawings."],
            ["LOD 350", "Coordination &amp; Construction Documentation", "Integration with structural and MEP systems, connection details, clash-resolution models, and comprehensive construction drawings."],
            ["LOD 400", "Fabrication &amp; Shop Drawing Support", "Detailed components suitable for fabrication, custom joinery details, façade systems, and manufacturer-specific information."],
            ["LOD 500", "As-Built / Facility Management Model", "Verified record model reflecting actual construction, asset data, maintenance and facility management information."]], [14, 28, None])), cont="Appendix"),
]
PREF = [sec("Preface", "", "Preface", [
    P("Thank you for considering Collaborative Architecture for your project. This form helps us understand what you are planning, why you would like to work with us, and the time, budget and fee you have in mind, so that our first conversation is a useful one.")
    + P('Please complete as much as you can; where something is not yet known, say so. Save the completed form and email it, with any drawings, photographs or references, to <a href="mailto:enquiry@collaborativearchitecture.com">enquiry@collaborativearchitecture.com</a>, or send it to the studio you are in touch with.')
    + G("Everything you share is held in confidence and used only to assess your enquiry and prepare our response.", "Confidentiality"),
    '<h3 style="margin-top:26px">Document index</h3><table class="ix"><tr><th class="mono" style="width:34%">Volume</th><th class="mono">Document</th></tr>'
    + "".join(f'<tr>{D.PRE(c, cls="lod")}{D.PRE(d)}</tr>' for c, d in [("CA – CR – VOL I", "Project Enquiry Form · This document")]) + "</table>",
    '<p style="font-style:italic;font-size:11.5px;color:var(--concrete);margin-top:150px">Note: this form is the intellectual property of Collaborative Architecture™. It is issued for enquiries to the studio and shall not in part or in full be reproduced, or used for any other purpose, without prior written consent from Collaborative Architecture.</p>'])]

def body_page(content, right, folio):
    return (f'<section class="page">\n<header class="rh mono">{LOCK}<span class="r">{right}</span></header>\n'
            f'<main>{"".join(content)}</main>\n<footer class="sig mono fo"><div class="folio">{folio:02d}</div></footer>\n</section>')
def field(k, mt=None):
    st = f' style="margin-top:{mt}px"' if mt else ""
    return f'<div class="field"{st}><span class="mono k">{k}</span><span class="v"></span></div>'
res = asyncio.run(paginate([PREF, S]))
for (pages, rep), nm in zip(res, ['front', 'body']): print(nm, len(pages), rep)
WEB = "https://www.collaborativearchitecture.com"
Pg = [f'''<section class="page cover">
<a href="{WEB}" class="lock"><img src="logo.png" alt=""><span class="t">Collaborative<br>Architecture</span></a>
<div class="mono code">{CODE}<br>Client Resources</div>
<h1 class="disp">Project<br>Enquiry<br><span>Form</span></h1>
<div class="mono sub">Mumbai Studio · Riyadh Studio</div>
<div class="hr"></div>
<div class="mono princ"><span>Innovative</span><span>Responsive</span><span>Performative</span><span>Collaborative</span></div>
</section>''',
'''<section class="page quote">
<div class="disp mark">&ldquo;</div>
<div class="disp q">Our projects evolve out of a meaningful convergence of <i>people, places, culture, climate, ecology</i> and <i>economics.</i></div>
<div class="mono att">Collaborative Architecture</div>
</section>''']
Pg += [("body", pg, CODE) for pg in res[0][0]] + [("body", pg, "Project Enquiry Form") for pg in res[1][0]]
Pg.append(("body", ['<div class="sec"><div class="mono eb">Submission</div><h2 class="disp"><span>Declaration</span></h2></div>'
    + P("I confirm that the information in this form is correct to the best of my knowledge, and I consent to Collaborative Architecture holding it in confidence to respond to this enquiry.")
    + FT(["Project / working title", "Date submitted"], True)
    + '<div class="subm"><h4>Submitted by</h4>' + field("Name") + field("Designation") + field("Date") + field("Signature", 26) + '</div>'
    + f'<div class="nl cbi">{CB("newsletter")}<span>I would like to receive Collaborative Architecture’s newsletter (optional)</span></div>'
    + '<div class="mono lbl4">For studio use</div>' + FT(["Enquiry reference no.", "Received by / date", "Assigned to", "Response sent (date)", "Outcome (meeting, proposal, referral, declined)"], True)], CODE))
Pg.append(re.search(r'<section class="page last">.*?</section>', TPL, re.S).group(0))
out = [body_page(x[1], x[2], i + 1) if isinstance(x, tuple) else x for i, x in enumerate(Pg)]
(B / 'pef.html').write_text('<!DOCTYPE html>\n<html lang="en-GB"><head><meta charset="utf-8"><title>Project Enquiry Form</title>\n'
    f'<link rel="stylesheet" href="ca-document.css"><style>{EXTRA_CSS}</style></head><body>\n' + "\n".join(out) + "\n</body></html>")
print('total pages', len(out))
