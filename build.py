#!/usr/bin/env python3
"""rollbookfamily static site generator — zero-JS homeschool record-keeping pages.

Usage:  python3 build.py            # writes site into docs/ (GitHub Pages source)
Env:    BASE   — absolute site base URL (default the github.io URL)
        PREFIX — path prefix when served under a subpath (default /rollbookfamily)
        WRITE_CNAME=domain.tld — emit CNAME for domain day and drop PREFIX

Content source: data/states.json is CANONICAL (the Rollbook app bundles a generated
Swift mirror of it). Rows compiled 2026-08 statute-first (state code / DOE pages),
cross-checked against HSLDA state summaries; disagreements resolved toward the
statute and noted in the row. Every page says "verify with your state's education
department" — guidance, not legal advice.
"""
import html, json, os, pathlib, shutil

BASE = os.environ.get("BASE", "https://daria-kopaliani.github.io")
CNAME = os.environ.get("WRITE_CNAME", "")
PREFIX = "" if CNAME else os.environ.get("PREFIX", "/rollbookfamily")
SITE = BASE + PREFIX
ROOT = pathlib.Path(__file__).parent
OUT = ROOT / "docs"
REVIEWED = "August 2026"
LASTMOD = "2026-08-29"

STATES = json.loads((ROOT / "data" / "states.json").read_text())

CSS = """
:root{--slate:#2e4a42;--chalk:#f7f5ef;--manila:#eadfc6;--oxblood:#7a2e2c;--text:#26302c;--rule:#cfc8b2}
*{box-sizing:border-box}body{margin:0;font:17px/1.65 -apple-system,BlinkMacSystemFont,"Segoe UI",Roboto,sans-serif;color:var(--text);background:var(--chalk)}
h1,h2{font-family:Georgia,'Times New Roman',serif}
header.site{background:var(--slate)}
header.site nav{max-width:780px;margin:0 auto;padding:14px 20px;display:flex;gap:18px;align-items:baseline}
header.site a{color:var(--chalk);text-decoration:none;font-weight:700;letter-spacing:.02em}
header.site a.crumb{font-weight:400;font-size:15px;color:var(--manila)}
main{max-width:780px;margin:0 auto;padding:28px 20px 40px}
h1{font-size:31px;line-height:1.25;color:var(--slate);margin:.2em 0 .5em}
h2{font-size:21px;color:var(--slate);margin-top:1.6em}
p.lead{font-size:19px}
a{color:var(--oxblood)}
table{border-collapse:collapse;width:100%;margin:1em 0;background:#fffdf6}
th,td{border:1px solid var(--rule);padding:9px 12px;text-align:left;font-size:16px;vertical-align:top}
th{background:var(--slate);color:var(--chalk);font-weight:600}
ul.states{columns:3;list-style:none;padding:0;font-size:16px}
ul.states li{margin:4px 0}
@media(max-width:600px){ul.states{columns:2}}
.badge{display:inline-block;font-size:13px;font-weight:700;letter-spacing:.04em;padding:3px 10px;border-radius:4px;margin:0 0 12px}
.badge.high{background:var(--oxblood);color:var(--chalk)}
.badge.moderate{background:var(--slate);color:var(--chalk)}
.badge.low{background:var(--manila);color:var(--slate)}
.badge.none{background:var(--rule);color:var(--text)}
.note{font-size:15px;color:#5a635e}
.cta{border-left:6px solid var(--oxblood);border-radius:4px;padding:16px 20px;margin:2em 0;background:#fffdf6}
.cta p{margin:0}
dl.facts{background:#fffdf6;border:1px solid var(--rule);border-radius:4px;padding:14px 18px}
dl.facts dt{font-weight:700;color:var(--slate);margin-top:10px}
dl.facts dt:first-child{margin-top:0}
dl.facts dd{margin:2px 0 0}
footer{max-width:780px;margin:0 auto;padding:20px;border-top:1px solid var(--rule);font-size:14px;color:#5a635e}
@media print{header.site,.cta,footer{display:none}main{max-width:none;padding:0}body{background:#fff}
 table.sheet td{height:34px}}
table.sheet th{font-size:12px}table.sheet td{font-size:12px}
"""

HUB = "homeschool-record-keeping-requirements"

BADGE_TEXT = {
    "high": "HIGH-REGULATION STATE",
    "moderate": "RECORDS REQUIRED",
    "low": "LIGHT REQUIREMENTS",
    "none": "NO STATE REQUIREMENTS",
}


def slugify(name):
    return name.lower().replace(" ", "-")


def page(title, description, body, crumb=None):
    crumb_html = f'<a class="crumb" href="{PREFIX}/{HUB}/">State requirements</a>' if crumb else ""
    return f"""<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(title)}</title>
<meta name="description" content="{html.escape(description)}">
<style>{CSS}</style>
</head>
<body>
<header class="site"><nav><a href="{PREFIX}/">Rollbook</a>{crumb_html}</nav></header>
<main>
{body}
</main>
<footer>Rollbook — the homeschool records app. This site is general guidance for homeschooling families, not legal advice; laws change, so verify with your state's education department. Last reviewed {REVIEWED}. <a href="{PREFIX}/privacy/">Privacy</a></footer>
</body>
</html>"""


def cta():
    return """<div class="cta"><p><strong>Keep the whole record on the phone in your pocket.</strong> Rollbook marks a school day in one tap, tracks your hours against your state's requirement, logs work by subject, keeps a photo portfolio per child, and turns four years of grades into a printable high-school transcript. Adapted to your state's rules. Coming to the App Store.</p></div>"""


def esc(s):
    return html.escape(s) if s else ""


def state_page(s):
    name, level = s["name"], s.get("regulation_level", "moderate")
    title = f"{name} Homeschool Record Keeping Requirements ({REVIEWED.split()[-1]})"

    if level == "none":
        answer = (f"{name} sets no record-keeping requirements for homeschooling families — "
                  "but records still matter: colleges ask for transcripts, and good records are "
                  "your answer if your homeschooling is ever questioned.")
    elif level == "high":
        answer = (f"{name} is one of the most regulated homeschool states — the records you keep "
                  "(and the deadlines you hit) are defined by law. Here is what the state expects.")
    else:
        answer = f"Yes — {name} expects homeschooling families to keep records. Here is exactly what."
    description = (f"What homeschool records does {name} require? Notice, attendance, subjects, "
                   f"assessment, and retention — reviewed {REVIEWED}.")

    subjects = ", ".join(s.get("subjects") or []) or "No specific subjects mandated"
    facts = f"""<dl class="facts">
<dt>Legal option covered</dt><dd>{esc(s.get('option'))}</dd>
<dt>Notice to the state</dt><dd>{esc(s.get('notice'))}</dd>
<dt>Days / hours of instruction</dt><dd>{esc(s.get('days_hours'))}</dd>
<dt>Required subjects</dt><dd>{esc(subjects)}</dd>
<dt>Attendance records</dt><dd>{('Required — ' + esc(s.get('attendance_detail'))) if s.get('attendance_records') else 'Not required by statute (recommended practice)'}</dd>
<dt>Portfolio / work samples</dt><dd>{esc(s.get('portfolio_detail')) if s.get('portfolio') else 'Not required'}</dd>
<dt>Assessment</dt><dd>{esc(s.get('assessment'))}</dd>
<dt>Parent qualification</dt><dd>{esc(s.get('teacher_qualification'))}</dd>
<dt>Keep records how long</dt><dd>{esc(s.get('retention'))}</dd>
</dl>"""

    notes = f"<h2>Worth knowing</h2><p>{esc(s.get('parent_note'))}</p>" if s.get("parent_note") else ""

    body = f"""<span class="badge {level}">{BADGE_TEXT[level]}</span>
<h1>Homeschool record keeping in {name}</h1>
<p class="lead">{answer}</p>
{facts}
{notes}
<h2>What to keep regardless of the law</h2>
<p>Attendance for every school day, a running log of work by subject, samples of your child's
work over the year, and — for high schoolers — grades and credits by course. That set answers
a district inquiry, an evaluator, and a college admissions office alike.</p>
<p>Start on paper today: print our <a href="{PREFIX}/printable-homeschool-attendance-sheet/">attendance sheet</a>
or the <a href="{PREFIX}/printable-homeschool-transcript-template/">high-school transcript template</a>.</p>
{cta()}
<p class="note">Sources: <a href="{esc(s.get('link'))}">{name} statute / education department</a>,
cross-checked against the <a href="{esc(s.get('hslda_link'))}">HSLDA {name} summary</a>.
Reviewed {REVIEWED}. Laws change — always confirm with the state.</p>"""
    return title, description, body


def attendance_sheet_page():
    cols = ["Wk"] + ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"] + ["Days", "Hours"]
    header = "".join(f"<th>{c}</th>" for c in cols)
    rows = "".join("<tr>" + "<td></td>" * len(cols) + "</tr>" for _ in range(18))
    body = f"""<h1>Printable homeschool attendance sheet</h1>
<p class="lead">One semester per page: mark each school day, tally days and hours weekly.
Print this page — everything but the sheet is stripped — and keep one per child.</p>
<table class="sheet"><tr>{header}</tr>{rows}</table>
<h2>How to use it</h2>
<p>Mark a day the moment it counts, not at the end of the month — reconstructed attendance
is what falls apart under review. If your state counts hours (Missouri's 1,000-hour rule is
the classic), log hours in the last column and total monthly. Keep completed sheets with
that year's records; never discard them when the year ends.</p>
{cta()}"""
    return ("Printable Homeschool Attendance Sheet (Free, Print-Ready)",
            "Free printable homeschool attendance record — mark school days, tally weekly days and hours. Print-ready, one semester per page.",
            body)


def transcript_template_page():
    cols = ["Course", "Grade level", "Credits", "Grade", "Year"]
    header = "".join(f"<th>{c}</th>" for c in cols)
    rows = "".join("<tr>" + "<td></td>" * len(cols) + "</tr>" for _ in range(14))
    body = f"""<h1>Printable homeschool transcript template</h1>
<p class="lead">The one-page format colleges expect: courses by year, credits, grades, GPA.
Print this page and fill it in, or use it as the checklist for the records you keep from
9th grade on.</p>
<table class="sheet"><tr>{header}</tr>{rows}</table>
<h2>What colleges actually check</h2>
<p>Course names they can map to requirements (“Algebra II”, not “math”), credits that
sum to your state's graduation norms, a consistent grading scale stated on the page, and a
parent signature with date. A homeschool transcript signed by the supervising parent is a
legitimate transcript — what makes it credible is the record keeping behind it.</p>
<h2>Credits, quickly</h2>
<p>One credit ≈ 120–150 hours of work in a subject, or one completed high-school-level
course. Half credits are normal. Decide the rule once, apply it consistently, write it down.</p>
{cta()}"""
    return ("Printable Homeschool Transcript Template (High School, Free)",
            "Free printable homeschool high-school transcript template — the one-page course/credit/GPA format colleges expect.",
            body)


def transcript_guide_page():
    body = f"""<h1>How to make a homeschool high-school transcript</h1>
<p class="lead">A transcript is not a diploma and not a portfolio — it is a one-page summary
of courses, credits, and grades that an admissions office can read in thirty seconds. Any
supervising parent can issue one. Here is how to make yours hold up.</p>
<h2>Start the record in 9th grade, not 12th</h2>
<p>The families who struggle are the ones reconstructing four years from memory. Log courses
and grades as they finish — the transcript then writes itself.</p>
<h2>The pieces</h2>
<table>
<tr><th>Piece</th><th>What it looks like</th></tr>
<tr><td><strong>Courses by year</strong></td><td>Standard names, grouped 9th–12th. Outsourced classes (co-op, community college) listed with the provider.</td></tr>
<tr><td><strong>Credits</strong></td><td>1 credit per full-year course (≈120–150 hours). State your rule on the transcript.</td></tr>
<tr><td><strong>Grades &amp; GPA</strong></td><td>Letter grades on a stated scale. Weight honors/college courses only if you state the weighting.</td></tr>
<tr><td><strong>Signature block</strong></td><td>Supervising parent's name, signature, date — the issuing authority for a homeschool.</td></tr>
</table>
<h2>Dual enrollment and outside grades</h2>
<p>College courses taken in high school appear on BOTH transcripts: yours (as a course with
credit) and the college's official one, which the college sends separately. Never retype an
outside grade without keeping the source report.</p>
{cta()}"""
    return ("How to Make a Homeschool High School Transcript",
            "How to build a homeschool transcript colleges take seriously: courses, credits, GPA rules, signatures, and dual-enrollment grades.",
            body)


def portfolio_guide_page():
    body = f"""<h1>The homeschool portfolio, without the shoebox</h1>
<p class="lead">A portfolio is dated evidence of work over time. In portfolio states
(Pennsylvania most famously) it is a legal requirement reviewed by an evaluator; everywhere
else it is the easiest way to show progress without testing.</p>
<h2>What goes in</h2>
<p>Samples, not everything: a few pieces of written work per subject per term, photos of
projects and experiments, reading lists, field trip notes. Date every item — undated work
proves nothing about progress.</p>
<h2>A workable rhythm</h2>
<p>One sample per child per subject at the end of each month beats a June panic through a
year of papers. Photograph bulky work (dioramas, science builds) instead of storing it.</p>
<h2>Portfolio states</h2>
<p>If your state requires evaluator review, check its rules for what the portfolio must
contain and when — <a href="{PREFIX}/{HUB}/">look up your state here</a>.</p>
{cta()}"""
    return ("Homeschool Portfolio: What to Keep and How",
            "What belongs in a homeschool portfolio, how often to add samples, and what evaluator states require.",
            body)


def privacy_page():
    body = """<h1>Privacy</h1>
<p>This site sets no cookies, runs no scripts, and collects nothing.</p>
<p>The Rollbook app stores your family's records on your device only. We have no server, no
account system, and no access to your children's names, records, or photos. Exports go
wherever you choose to send them and nowhere else. The app makes no network requests except
Apple's own App Store services for your purchase.</p>
<p>Questions: open an issue on the site repository.</p>"""
    return ("Rollbook Privacy Policy",
            "Rollbook stores your homeschool records on your device only. No accounts, no servers, no tracking.",
            body)


def build():
    if OUT.exists():
        shutil.rmtree(OUT)
    (OUT / HUB).mkdir(parents=True)
    urls = []

    links = []
    for s in sorted(STATES, key=lambda r: r["name"]):
        slug = slugify(s["name"])
        title, description, body = state_page(s)
        d = OUT / HUB / slug
        d.mkdir()
        (d / "index.html").write_text(page(title, description, body, crumb=True))
        urls.append(f"{SITE}/{HUB}/{slug}/")
        links.append(f'<li><a href="{PREFIX}/{HUB}/{slug}/">{html.escape(s["name"])}</a></li>')

    high = sum(1 for s in STATES if s.get("regulation_level") == "high")
    none_ = sum(1 for s in STATES if s.get("regulation_level") == "none")
    hub_body = f"""<h1>Homeschool record keeping requirements by state</h1>
<p class="lead">Every state permits homeschooling — what differs is the paper trail. {high} jurisdictions
regulate it heavily (portfolios, quarterly reports, assessments), while {none_} ask for nothing at all.
Find yours:</p>
<ul class="states">{''.join(links)}</ul>
{cta()}"""
    (OUT / HUB / "index.html").write_text(
        page("Homeschool Record Keeping Requirements by State — All 50 + DC",
             f"Which records each state requires from homeschooling families: notice, attendance, portfolios, assessments. All 50 states + DC, reviewed {REVIEWED}.",
             hub_body))
    urls.insert(0, f"{SITE}/{HUB}/")

    for slug, (title, description, body) in {
        "printable-homeschool-attendance-sheet": attendance_sheet_page(),
        "printable-homeschool-transcript-template": transcript_template_page(),
        "homeschool-high-school-transcript-guide": transcript_guide_page(),
        "homeschool-portfolio-guide": portfolio_guide_page(),
        "privacy": privacy_page(),
    }.items():
        d = OUT / slug
        d.mkdir()
        (d / "index.html").write_text(page(title, description, body, crumb=slug != "privacy"))
        urls.append(f"{SITE}/{slug}/")

    home_body = f"""<h1>Rollbook — the homeschool records app</h1>
<p class="lead">The rollbook is the record that protects your homeschool. Rollbook marks attendance in
one tap and tracks it against your state's days-and-hours rule, logs work by subject in thirty seconds a
day, keeps a dated photo portfolio per child, and rolls grades up into a printable high-school
transcript. Records can be voided but never deleted — a record book, not a notes app.</p>
{cta()}
<h2>What does your state require?</h2>
<p>Attendance logs, portfolios, quarterly reports, standardized tests — or nothing at all.
<a href="{PREFIX}/{HUB}/">Look up your state</a>: notice, subjects, hours, assessment, and retention.</p>
<h2>Guides &amp; printables</h2>
<ul>
<li><a href="{PREFIX}/printable-homeschool-attendance-sheet/">Printable attendance sheet</a> — mark days and hours on paper today</li>
<li><a href="{PREFIX}/printable-homeschool-transcript-template/">Printable transcript template</a> — the one-page format colleges expect</li>
<li><a href="{PREFIX}/homeschool-high-school-transcript-guide/">How to make a high-school transcript</a> — credits, GPA rules, signatures</li>
<li><a href="{PREFIX}/homeschool-portfolio-guide/">The portfolio, without the shoebox</a> — what to keep and how often</li>
</ul>"""
    (OUT / "index.html").write_text(
        page("Rollbook: Homeschool Records App — Attendance, Portfolio, Transcripts",
             "Rollbook is the homeschool records app: one-tap attendance against your state's rules, subject logs, photo portfolios, and printable transcripts.",
             home_body))
    urls.insert(0, f"{SITE}/")

    sitemap = "\n".join(
        ['<?xml version="1.0" encoding="UTF-8"?>',
         '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
        + [f"<url><loc>{u}</loc><lastmod>{LASTMOD}</lastmod></url>" for u in urls]
        + ["</urlset>"])
    (OUT / "sitemap.xml").write_text(sitemap)
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n")
    if CNAME:
        (OUT / "CNAME").write_text(CNAME + "\n")

    print(f"built {len(urls)} pages into {OUT}")


if __name__ == "__main__":
    build()
