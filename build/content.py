# -*- coding: utf-8 -*-
"""
Content layer for the 2027-28 copy.
build/content.json is produced from the two content PDFs by build/import_pdf.py.
This module turns each page of that copy into page objects and HTML blocks.
"""
import json, os, re, html
import photo_map as PM

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = json.loads(open(os.path.join(HERE, "content.json"), encoding="utf-8").read()
                 .replace("Yes, the hostel and mess are part of the gallery.", "Ask Admissions for the latest hostel photographs, or see the hostel when you visit the campus."))      # the gallery shows college photographs only

# Instructions to the web team inside the copy: carried out in the build, not printed.
SKIP_SECTIONS = {"Suggested structured data", "Alt text guidance for the website team"}
SKIP_PARAS = ("Web design note",)

# ------------------------------------------------------------------ writer's notes
# The copy also carries remarks about itself (what a page is for, what the writer was not told).
# They are notes for the college, not information for students, so they are left out here.
NOTE_SECTIONS = {"How to use this page", "Tips for using the gallery", "How we publish news"}
RENAME = {("accreditations", "Why this page matters"): "Why approvals matter", ("admission/scholarships", "Why this page matters"): "Why financial support matters",
          ("admission/pay-fees", "Who this page is for"): "Who can pay online", ("accreditations", "Bodies that appear on this page"): "Approving and affiliating bodies"}
NOTE_REWRITE = [
 ("This page answers the most common questions about admission to Jai Bharath Group of Educational Institutions for 2027-28: who can apply,", "Common questions about admission to Jai Bharath Group of Educational Institutions for 2027-28: who can apply,"),
 ("This page carries announcements and events from", "Announcements and events from"),
 (", which is why the add-on choices on this page were selected", ""), (", which are described on their own pages", ""),
 (", so this page explains the structure and links the documents institution by institution", ""), (", so this page leans on investigation and evidence practice", ", with a focus on investigation and evidence practice"),
 (", and the pages and promotional material should never describe it as such", ""), (" described elsewhere on this website", ""), ("add-on described on the CSE page", "add-on"),
 ("The Community and Student Welfare pages of this website describe these activities in more detail.", ""), ("On this page and from Admissions.", "From Admissions."),
 (" described on the CSE page", "")]
NOTE_SENTENCE = re.compile(r"not stated at this stage|certificate is stated at this stage|^\s*Not at this stage\.|^\s*This page (explains|describes)|pages of this website|has its own (detailed )?page|has its own page linked|"
                           r"remain as stated there|are as listed above|amounts are listed on this page|^\s*It does not list amounts|only where the page states it|branch pages describe the subjects|are on the page of each diploma|"
                           r"add-on pages explain each programme|Detailed pages for each branch|on its programme page|It is written to help you ask|Each document is provided as a PDF|Every course has its own page", re.I)
ORPHAN = re.compile(r"^\s*(Admissions can share the (present|current|latest) (arrangement|details)\.|Any external certificate depends on the provider’s own requirements\.)\s*$")

def strip_text(t):
    for a, b in NOTE_REWRITE: t = t.replace(a, b)
    if not NOTE_SENTENCE.search(t) and not any(NOTE_SENTENCE.search(x) for x in re.split(r"(?<=[.?!])\s+", t)): return t
    out, cut = [], False
    for x in re.split(r"(?<=[.?!])(?=\s+)", t):
        if NOTE_SENTENCE.search(x.strip()): cut = True; continue
        if cut and ORPHAN.match(x): continue
        cut = False; out.append(x)
    return "".join(out)

def strip_runs(runs):
    """Runs without the notes, or None when nothing (or only an unanswered question) is left."""
    new = [[strip_text(t), b] for t, b in runs]
    if new == [list(r) for r in runs]: return runs
    new = [r for r in new if r[0]]
    body = [r for r in new if not r[1] and r[0].strip()]
    if not body and any(not b and t.strip() for t, b in runs): return None
    return new or None

def strip_block(b):
    if b["k"] == "p":
        r = strip_runs(b["runs"]); return dict(b, runs=r) if r else None
    if b["k"] == "table":
        rows = []
        for row in b["rows"]:
            cells = [strip_text(c) if isinstance(c, str) else strip_runs(c) for c in row]
            if all(c and plain_cell(c).strip() for c in cells): rows.append(cells)
        return dict(b, rows=rows) if rows else None
    items = [r for r in (strip_runs(x) for x in b["items"]) if r]
    return dict(b, items=items) if items else None

# ------------------------------------------------------------------ photos
PHOTOS = {
 "campus": "Students and staff in front of the main college building",
 "robotics": "Four students assembling a humanoid robot in a robotics laboratory",
 "computing": "Students working at computers in a Jai Bharath computer lab while a teacher speaks",
 "lecture": "A speaker explaining machine learning to students in the seminar hall at Jai Bharath",
 "management": "Jai Bharath MBA students in formal wear with their guests and faculty",
 "socialwork": "Two social work students listening to village residents on a veranda",
 "polytechnic": "An instructor showing polytechnic students how to use a lathe",
 "health": "Health inspector trainees collecting a water sample beside a village water source",
 "admission": "An admissions counsellor explaining options to a student and parents",
 "library": "Students reading at long tables in a bright college library",
 "auditorium": "Guests on stage at the welcome programme for the 2025-27 MBA batch",
 "hostel": "A furnished hostel room with two beds, study desks and a window",
 "transport": "Students boarding a college bus on a campus road",
 "campuslife": "Jai Bharath students and a teacher standing together outdoors",
 "techfest": "Students demonstrating wheeled robots and a drone at a technical fest",
 "artsfest": "Staff in Kerala dress around a large flower carpet during Onam at Jai Bharath",
 "sports": "Students playing football on a campus ground",
 "gate": "The Jai Bharath main entrance gate with the college building behind it",
 "convocation": "Graduates and faculty in gowns on the college steps",
 "atrium": "Students holding certificates with faculty in the college lobby",
 "kif": "Jai Bharath students at the Kerala Innovation Festival",
 "nipm": "Guests on stage at the NIPM student chapter inauguration",
 "newyear": "Students and staff at the New Year 2025 celebration on campus",
 "christmas": "Students and staff in Santa hats at the Christmas celebration",
 "outbound": "Students in a team challenge during outbound training",
 "ngil": "Jai Bharath MBA students in helmets at NITTA Gelatin India Limited",
 "nssgroup": "Jai Bharath NSS volunteers gathered for a group photo at their camp",
 "nssteam": "Six Jai Bharath NSS volunteers smiling outside a building at their camp",
 "nsscamp": "NSS camp members seated around a courtyard lit by candles at night",
 "placement": "Jai Bharath MBA graduates in caps and gowns with a teacher",
 "datascience": "A student studying data visualisations on a large screen",
 "cybersecurity": "Students monitoring screens in a security operations room",
 "forensics": "A student examining an opened hard drive and a phone as digital evidence",
 "iot": "Students wiring sensors and microcontroller boards at a workbench",
 "network": "A student connecting network cables in a server room",
 "civil": "Civil engineering students using a total station and drawings at a construction site",
 "cnc": "A student operating a CNC milling machine",
 "automobile": "Automobile engineering students inspecting a car engine",
 "electrical": "Electrical engineering students testing a control panel with a multimeter",
 "automation": "Students programming an industrial robot arm beside a conveyor",
 "inspection": "A trainee checking a welded pipe with an ultrasonic testing probe",
 "marketing": "Students filming a short product video in a studio",
 "finance": "A visiting faculty member speaking to students about the Union Budget",
 "aviation": "Airport ground staff trainees in a terminal with an aircraft outside",
 "logistics": "Jai Bharath MBA students wearing safety helmets on an industrial visit",
 "analytics": "Students and faculty at the Power BI masterclass at Jai Bharath",
 "psychology": "A psychology student taking notes during a counselling practice session",
 "foodcheck": "Two health inspector trainees checking food hygiene in an institutional kitchen",
 "mentor": "A career mentor reviewing a study plan with a student",
 "ecelab": "Students testing a circuit board with an oscilloscope in an electronics laboratory",
 "commerce": "Commerce and management students discussing a business case around a table",
 "medsci": "Para medical students and an instructor around an anatomical model",
 "appdev": "Two students building a mobile app on a laptop and a phone",
 "incubator": "A student startup team discussing a device prototype",
 "pathway": "Five students from different courses walking on a campus path",
 "counsel": "A counsellor talking with two students about their course choices",
 "stages": "Three students at different stages of study talking on college steps",
 "mcalab": "Three computer applications students reviewing a software project on a large screen",
 "community": "A social work student leading a community meeting under a tree",
 "ailab": "Two engineering students testing a robotic arm with a camera in an artificial intelligence lab",
 "bbapresent": "A business student presenting charts to classmates",
 "bbaproject": "Four students planning a business project with notes on a glass wall",
 "medlab": "Health science students in white coats using a microscope",
 "evlab": "Engineering students and an instructor working on an electric vehicle chassis",
 "nipmcert": "MBA students holding certificates with guests and faculty at the NIPM student chapter programme",
 "achievers": "MBA students with their certificates beside faculty and guests at the HR Symposium",
 "seminarhall": "Students seated in the Jai Bharath hall during the HR Symposium",
 "symposium": "The HR Symposium 2K26 in the Jai Bharath hall, seen from the upper floor",
 "dance": "Five students performing a classical dance at the HR Symposium 2K26",
 "lasquadra": "MBA students and faculty in team shirts at the La Squadra outbound camp",
 "launch": "Faculty and students cutting a cake at the La Squadra Christmas celebration",
 "alumnimeet": "Alumni and faculty beside the La Squadra welcome board",
 "studio": "MBA students with their host on a television studio floor",
 "iimk": "Jai Bharath MBA students and faculty at the Indian Institute of Management Kozhikode",
 "bangalore": "MBA students in front of Vidhana Soudha during the industry immersion programme in Bengaluru",
 "tvs": "MBA students at TVS Motor Company during the See It Live industry immersion",
 "immersion": "MBA students with the See It Live banner on a company visit in Bengaluru",
 "nitta": "MBA students in green safety helmets on a visit to Nitta Gelatin India",
 "ictt": "Students of the supply chain and logistics development programme at the High Court water metro terminal in Kochi",
 "logisticssdp": "Students and faculty at the supply chain and logistics development programme in the seminar hall",
 "simulation": "Students around a table playing a stock exchange simulation game",
 "finquest": "Students and faculty at the launch of the FINQUEST 10X share trading simulation",
 "masterclass": "Students and faculty with the guest at the Vision to Impact masterclass",
 "softskills": "Students and faculty at the soft skills training programme in the college hall",
 "grooming": "MBA students at Holiday Inn Kochi for a dining etiquette and professional grooming session",
 "budget": "MBA students on stage at the Malayala Manorama Union Budget review in Kochi",
 "conclave26": "Jai Bharath students at the CII HR Conclave 2026",
 "hrpanel": "Panel guests, faculty and students at the HR Symposium 2K26",
 "sympogroup": "Students and faculty together in the college hall at the HR Symposium 2K26",
 "nipmhall": "MBA students with certificates at the NIPM student chapter inauguration in the college hall",
 "passingout": "Guests and faculty in academic robes at the MBA 2024 batch passing out ceremony",
 "synerix": "Student team of the national management fest Synerix 2K26",
 "synerixdance": "Students performing a dance at the Synerix 2K26 management fest",
 "conquest": "MBA students at the Conquest 2K26 outbound training",
 "conquestgame": "Students playing a team game at the Conquest 2K26 outbound training",
 "ethnic": "Faculty and guests in traditional dress on Ethnic Day",
 "onam26": "Students and faculty in traditional dress at the Onam celebration in the college hall",
 "flavoura": "Student band playing at the Flavoura '26 food and music festival",
 "flavourafood": "Students preparing food at a Flavoura '26 stall",
 "hrconclave": "Twelve Jai Bharath student volunteers with name badges at the HR Conclave",
}

DIM = {k: tuple(v) for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "photos.json"))).items()}      # full size of every photo; -md is 1280 and -sm 800 wide
ALTS = json.load(open(os.path.join(HERE, "alts.json"), encoding="utf-8"))
def alt(key): return html.escape(PHOTOS.get(key) or ALTS[key], quote=True)

def srcset(key, sizes):
    """All widths of a photo, so every screen gets a sharp one."""
    b, w = f"/assets/img/photos/{key}", DIM[key][0]
    big = f", {b}.webp {w}w" if w > 1280 else ""
    return f'srcset="{b}-sm.webp 800w, {b}-md.webp {min(w, 1280)}w{big}" sizes="{sizes}"'

def photo(key, cls="", small=False, eager=False):
    """One photo, never cropped: cards are 16:9 and take the "-c" version of a photo of another shape."""
    if "+" in key: return f'<div class="pstack{" p43" if all(DIM[k][0] / DIM[k][1] < 1.4 for k in key.split("+")) else ""}">{"".join(photo(k, cls, small, eager) for k in key.split("+"))}</div>'
    natural = bool({"tall", "whole"} & set(cls.split()))
    f = key if natural or key + "-c" not in DIM else key + "-c"
    w, h = DIM[f]
    sizes = "(max-width:760px) 100vw, 640px" if small or natural else "(max-width:760px) 100vw, 860px"
    return (f'<figure class="photo {cls}"><img src="/assets/img/photos/{f}-md.webp" {srcset(f, sizes)} alt="{alt(key)}" width="{w}" height="{h}"'
            f'{"" if eager else " loading=" + chr(34) + "lazy" + chr(34)} decoding="async"></figure>')

# ------------------------------------------------------------------ text helpers
def esc(s): return html.escape(s, quote=False)
def plain(runs): return "".join(r[0] for r in runs)
def norm(s): return re.sub(r"\W+", " ", s.lower()).strip()

LINKS = [(re.compile(r"\+91 95621 18591"), "tel:+919562118591"), (re.compile(r"\+91 99471 18591"), "tel:+919947118591"),
         (re.compile(r"\+91 75599 99197"), "https://wa.me/917559999197"), (re.compile(r"0484 265 5001"), "tel:04842655001"),
         (re.compile(r"\+91 81380 82120"), "tel:+918138082120"), (re.compile(r"\+91 89215 83695"), "tel:+918921583695"),
         (re.compile(r"1800-180-5522"), "tel:18001805522"), (re.compile(r"[\w.]+@[\w.]+\.\w+"), "mailto:")]
def linkify(t):
    for rx, to in LINKS:
        t = rx.sub(lambda m: f'<a class="tl" href="{to + m.group(0).rstrip(".") if to == "mailto:" else to}">{m.group(0).rstrip(".")}</a>' + ("." if m.group(0).endswith(".") else ""), t)
    return t

def fmt(runs):
    return "".join(f"<b>{linkify(esc(t))}</b>" if b else linkify(esc(t)) for t, b in merge(runs)).strip()

def merge(runs):
    out = []
    for t, b in runs:
        if out and (bool(out[-1][1]) == bool(b) or not t.strip()): out[-1][0] += t
        else: out.append([t, b])
    return out

def lead(runs):
    """(lead, rest_runs) for text that opens with a bold run, else None."""
    r = merge(runs)
    if not r or not r[0][1] or not r[0][0].strip(): return None
    t = r[0][0].strip()
    if len(r) == 1: return t, []
    if t[-1] not in ".:?!": return None
    return t, r[1:]

def title_case_first(t): return t[:1].upper() + t[1:]
def clean(t): return re.sub(r"[.:]$", "", t.strip())
def slug(t): return re.sub(r"[^a-z0-9]+", "-", t.lower()).strip("-")[:60]

# ------------------------------------------------------------------ page objects
class Page:
    def __init__(self, raw):
        self.raw, self.src = raw, raw["src"]
        self.name = re.sub(r"^Page \d+: ", "", raw["name"])
        m, self.buttons = {}, []
        for b in raw["sections"][0]["blocks"]:
            its = b["items"] if b["k"] == "ul" else [b["runs"]]
            for it in its:
                k, _, v = plain(it).partition(":"); m[k.strip()] = v.strip()
        self.url = m["URL"].strip("/"); self.title = m["Title"]; self.meta = m["Meta description"]
        self.kw = m.get("Keywords", ""); self.h1 = m["H1"]; self.hero = m["Hero line"]
        self.buttons = split_btns(m["Buttons"])
        self.quick, self.sections, self.close, self.close_btns = [], [], None, None
        for s in raw["sections"][1:]:
            if s["h"] in SKIP_SECTIONS or s["h"] in NOTE_SECTIONS: continue
            s = dict(s, h=RENAME.get((self.url, s["h"]), s["h"]), blocks=[x for x in map(strip_block, s["blocks"]) if x])
            blocks = []
            for b in s["blocks"]:
                t = plain(b["runs"]) if b["k"] == "p" else ""
                if t.startswith(SKIP_PARAS): continue
                if t.startswith("Buttons:"): self.close_btns = split_btns(t[8:]); continue
                if b["k"] == "p" and " · " in t and any(bd for _, bd in b["runs"]) and all(x.strip(" ·") == "" or bd for x, bd in b["runs"]) or re.fullmatch(r"Apply Now( · [\w ]+)+", t):
                    self.close_btns = split_btns(t); continue
                blocks.append(b)
            if s["h"] == "Quick answer": self.quick = blocks
            elif s["h"] == "Closing banner": self.close = clean_banner(plain(blocks[0]["runs"])) if blocks else None
            elif blocks: self.sections.append([s["h"], blocks])

    def faqs(self):
        out = []
        for h, bl in self.sections:
            for b in bl:
                for r in ([b["runs"]] if b["k"] == "p" else []):
                    l = lead(r)
                    if l and l[0].endswith("?") and l[1]: out.append((l[0], plain(l[1]).strip()))
        return out

    def absorb(self, other):
        """Add a second version of the same page, leaving out identical paragraphs."""
        seen = {norm(json.dumps(b)) for _, bl in self.sections for b in bl}
        idx = {h: i for i, (h, _) in enumerate(self.sections)}
        have_kw = {norm(k) for k in self.kw.split(",")}
        self.kw += "".join("," + k for k in other.kw.split(",") if norm(k) not in have_kw)
        for h, bl in other.sections:
            new = [b for b in bl if norm(json.dumps(b)) not in seen]
            if not new: continue
            i = next((i for i, (x, _) in enumerate(self.sections) if x == h), None)
            if h == "Course at a glance":
                have = {norm(plain_cell(r[0])): r for r in self.sections[0][1][0]["rows"]}
                for r in new[0]["rows"]:
                    k = norm(plain_cell(r[0]))
                    if k in have:
                        a, b = plain_cell(have[k][1]), plain_cell(r[1])
                        if norm(b) != norm(a): self.sections[0][1][0]["rows"].append([r[0], r[1]])
                    else: self.sections[0][1][0]["rows"].append(r)
            elif i is not None: self.sections[i][1].extend(new)
            else: self.sections.append([h, new])

def plain_cell(c): return c if isinstance(c, str) else plain(c)
def fmt_cell(c): return linkify(esc(c)) if isinstance(c, str) else fmt(c)
def clean_banner(t): return t.strip()
def split_btns(t): return [x.strip() for x in t.split("·") if x.strip()]

PAGES = [Page(r) for r in RAW]
SITE = {p.url: p for p in PAGES if p.src == "site"}
COURSE = {}
for _p in PAGES:
    if _p.src != "course": continue
    u = _p.url.replace("courses/", "")
    u = {"btech-cse-cybersecurity": "btech-cse-cyber-security"}.get(u, u)
    if u in COURSE: COURSE[u].absorb(_p)
    else: COURSE[u] = _p

# ------------------------------------------------------------------ blocks -> html
def cols_class(n, full, photos=False):
    if photos and full and n % 5 == 0: return "c5"
    if photos and full and n % 4 == 0: return "c4"
    if not full: return "c2"
    if n <= 3: return f"c{n}"
    if n == 4: return "c2"
    return "c3" if n % 3 != 1 else "c4"

# card groups that carry a photo on every card
PHOTO_CARDS = {"Why Students Choose Jai Bharath", "Areas of Expertise", "Branches in detail", "The six diplomas", "MBA specialisations", "Programme highlights", "Specialisations"}

def cards(items, full, numbered=False, photos=None):
    """items: (title, [html paragraphs]); photos: the page whose photo list the cards use"""
    out = []
    for i, (t, ps) in enumerate(items):
        n = f'<span class="kn">{i+1:02d}</span>'
        body = "".join(f"<p>{p}</p>" for p in ps)
        if photos is not None: out.append(f'<div class="kcard pk">{photo(PM.find(photos, t), small=True)}<div class="pkb">{n}<div><h3>{esc(clean(t))}</h3>{body}</div></div></div>'); continue
        out.append(f'<div class="kcard">{n}<div><h3>{esc(clean(t))}</h3>{body}</div></div>')
    return f'<div class="kgrid {cols_class(len(items), full, photos is not None)}{" steps" if numbered else ""}">{"".join(out)}</div>'

def accordion(items):
    return '<div class="faq">' + "".join(f"<details><summary>{esc(q)}</summary><p>{a}</p></details>" for q, a in items) + "</div>"

def spec(rows):
    return '<dl class="spec">' + "".join(f"<div><dt>{fmt_cell(a)}</dt><dd>{fmt_cell(b)}</dd></div>" for a, b in rows) + "</dl>"

def table(b):
    h = "".join(f"<th>{fmt_cell(x)}</th>" for x in b["head"])
    r = "".join("<tr>" + "".join(f"<td>{'<b>' + fmt_cell(c) + '</b>' if i == 0 else fmt_cell(c)}</td>" for i, c in enumerate(row)) + "</tr>" for row in b["rows"])
    return f'<div class="table-wrap"><table class="data"><thead><tr>{h}</tr></thead><tbody>{r}</tbody></table></div>'

def tokens(blocks):
    """Flat list of ('p',html) ('lead',t,html) ('q',q,a) ('sub',t) ('ul'..) ('ol'..) ('table'..)"""
    out = []
    for b in blocks:
        if b["k"] == "p":
            l = lead(b["runs"])
            if l and not l[1]:
                out.append(("sub", l[0]) if l[0][-1] not in ".!" else ("p", f"<b>{esc(l[0])}</b>"))
            elif l and l[0].endswith("?"): out.append(("q", l[0], fmt(l[1])))
            elif l: out.append(("lead", l[0], fmt(l[1])))
            else: out.append(("p", fmt(b["runs"])))
        else: out.append((b["k"], b))
    return out

def items_html(b, full, photos=None):
    ls = [lead(x) for x in b["items"]]
    if all(l and l[1] for l in ls):
        return cards([(l[0], [title_case_first(fmt(l[1]))]) for l in ls], full, b["k"] == "ol", photos)
    if b["k"] == "ol": return '<ol class="apply-steps">' + "".join(f"<li><span>{fmt(x)}</span></li>" for x in b["items"]) + "</ol>"
    return '<ul class="ticks">' + "".join(f"<li><span>{fmt(x)}</span></li>" for x in b["items"]) + "</ul>"

def render(blocks, full=False, photos=None):
    tk, out, i = tokens(blocks), [], 0
    subs = [j for j, t in enumerate(tk) if t[0] == "sub"]
    while i < len(tk):
        k = tk[i][0]
        if k in ("lead", "q"):
            j = i
            while j < len(tk) and tk[j][0] == k: j += 1
            grp = [(t[1], t[2]) for t in tk[i:j]]
            if k == "q": out.append(accordion(grp))
            elif len(grp) == 1: out.append(f'<div class="callout"><h3>{esc(clean(grp[0][0]))}</h3><p>{title_case_first(grp[0][1])}</p></div>')
            else: out.append(cards([(a, [title_case_first(b)]) for a, b in grp], full, photos=photos))
            i = j
        elif k == "sub":
            # a run of "sub + paragraphs" becomes a card group
            grp, j = [], i
            while j < len(tk) and tk[j][0] == "sub":
                e = j + 1
                while e < len(tk) and tk[e][0] == "p": e += 1
                if e == j + 1: break
                last = e == len(tk) or tk[e][0] != "sub"
                ps = [t[1] for t in tk[j + 1:e]]
                tail = []
                if last and len(grp) >= 1 and len(ps) > len(grp[-1][1]): tail = ps[len(grp[-1][1]):]; ps = ps[:len(grp[-1][1])]
                grp.append((tk[j][1], ps)); j = e
                if tail: out.append(("TAIL", tail)); break
            if len(grp) >= 2:
                t = out.pop() if out and isinstance(out[-1], tuple) else None
                out.append(cards(grp, full, photos=photos))
                if t: out += [f"<p>{x}</p>" for x in t[1]]
                i = j
            else:
                if out and isinstance(out[-1], tuple): out.pop()
                out.append(f'<h3 class="subh">{esc(clean(tk[i][1]))}</h3>'); i += 1
        elif k == "p": out.append(f"<p>{tk[i][1]}</p>"); i += 1
        elif k == "table":
            b = tk[i][1]
            out.append(spec(b["rows"]) if [plain_cell(x) for x in b["head"]] == ["Detail", "Information"] else table(b)); i += 1
        else: out.append(items_html(tk[i][1], full, photos)); i += 1
    return "".join(out)

def kind(blocks):
    ks = [t[0] for t in tokens(blocks)]
    if all(k == "p" for k in ks): return "text"
    if ks.count("q") >= 2 and ks.count("q") >= len(ks) - 2: return "faq"
    return "rich"

def size(blocks):
    n = 0
    for b in blocks:
        if b["k"] == "p": n += len(plain(b["runs"]))
        elif b["k"] == "table": n += 2000
        else: n += sum(len(plain(x)) for x in b["items"])
    return n

# ------------------------------------------------------------------ site page bands
def bands(sections, label, page, start=1, first_alt=False, faq_btns=""):
    """Full-width bands for a list of sections. No half-empty rows: text pairs with a photo or with other text."""
    out, i, n, alt, flip = [], 0, start, first_alt, False
    def pic(title): return PM.find(page, title)
    def eb():
        nonlocal n
        n += 1
        return f'<span class="eyebrow">{label} / {n-1:02d}</span>'
    def band(inner, dark=False):
        nonlocal alt
        if dark: out.append(f'<section class="sec tech-bg"><span class="glow2"></span><div class="wrap">{inner}</div></section>'); return
        out.append(f'<section class="sec{" alt" if alt else ""}"><div class="wrap">{inner}</div></section>'); alt = not alt
    def split(h, bl):
        nonlocal flip
        flip = not flip
        t = f'<div class="reveal stack">{eb()}<h2>{esc(h)}</h2>{render(bl)}</div>'
        f = f'<div class="reveal">{photo(pic(h), "tall")}</div>'
        side = ("pr" if flip else "pl") + (" short" if size(bl) < 430 and kind(bl) == "text" else "")      # photo right or left; a short text gets a smaller photo
        band(f'<div class="split psplit {side}" id="{slug(h)}">{t + f if flip else f + t}</div>')
    while i < len(sections):
        h, bl = sections[i]; k = kind(bl)
        if k == "faq":
            j = i
            while j < len(sections) and kind(sections[j][1]) == "faq": j += 1
            if j - i > 1:       # several question groups in a row: one titled photo per group
                rows = "".join(f'<div class="faq-layout wide" id="{slug(a)}"><div class="faq-side has-photo">{photo(pic(a), small=True)}<div>{eb()}<h2>{esc(a)}</h2></div></div><div>{render(b)}</div></div>' for a, b in sections[i:j])
                band(f'<div class="faq-groups">{rows}</div>'); i = j; continue
            panel = f'<aside class="faq-side tech-bg"><span class="glow2"></span><div><span class="eyebrow">Admissions</span><h3>Still have a question?</h3><p>Our admissions team can answer it.</p>{faq_btns}</div></aside>'
            band(f'<div id="{slug(h)}"><div class="sec-head reveal">{eb()}<h2>{esc(h)}</h2></div><div class="faq-layout wide">{panel}<div>{render(bl)}</div></div></div>'); i += 1; continue
        if k == "text":
            j = i
            while j < len(sections) and kind(sections[j][1]) == "text" and size(sections[j][1]) < 900: j += 1
            run = sections[i:j]
            if len(run) >= 2:
                three = len(run) % 3 != 1 and len(run) > 2 and max(size(b) for _, b in run) < 420
                cells = [f'<article class="tcard reveal" id="{slug(a)}">{photo(pic(a), small=True)}<div class="tb">{eb()}<h2>{esc(a)}</h2>{render(b)}</div></article>' for a, b in run]
                # an unfilled slot is completed with an admissions card
                if len(cells) % (3 if three else 2): cells.insert(1, f'<article class="tcard tcta reveal">{photo(pic("tile"), small=True)}<div class="tb"><span class="eyebrow">Admissions 2027–28</span><h2>Rise Beyond Limits.</h2><p>Talk to our admissions team about the course that fits you.</p>{faq_btns}</div></article>')
                band(f'<div class="tgrid{" t3" if three else ""}">{"".join(cells)}</div>'); i = j; continue
            split(h, bl); i += 1; continue
        if size(bl) < 620 and sum(len(b.get("items", [1])) for b in bl) <= 7: split(h, bl); i += 1; continue
        # rich: opening paragraphs sit beside the heading
        m = 0
        while m < len(bl) and bl[m]["k"] == "p" and tokens([bl[m]])[0][0] == "p": m += 1
        intro, rest = bl[:m], bl[m:]
        dark = any(b["k"] == "ol" for b in rest)
        if intro and rest:
            hd = f'<div class="hsplit reveal"><div>{eb()}<h2>{esc(h)}</h2></div><div>{render(intro)}</div></div>'
        else: hd = f'<div class="sec-head reveal">{eb()}<h2>{esc(h)}</h2></div>'
        band(f'<div id="{slug(h)}">{hd}{render(rest or intro, True, page if h in PHOTO_CARDS else None)}</div>', dark); i += 1
    return "".join(out)

# ------------------------------------------------------------------ course page sections
def course_sections(sections):
    """[(id, [titles], inner html)] — short neighbouring text sections share a row."""
    out, i = [], 0
    while i < len(sections):
        h, bl = sections[i]
        j = i
        while j < len(sections) and kind(sections[j][1]) == "text" and len(sections[j][1]) == 1 and size(sections[j][1]) < 640: j += 1
        if j - i >= 2:
            j = i + (j - i) // 2 * 2
            for a in range(i, j, 2):
                pair = sections[a:a + 2]
                out.append(("pair", [x[0] for x in pair], [render(x[1]) for x in pair]))
            i = j; continue
        out.append((kind(bl), [h], [render(bl)])); i += 1
    return out

# ------------------------------------------------------------------ add-on combinations
GROUPS = [ # key, label, url prefix, base course page, icon, level
 ("bba", "BBA", "bba-", "bba"), ("bcom", "B.Com", "bcom-", "bcom"), ("bca", "BCA", "bca-", "bca"),
 ("bsc", "B.Sc", "bsc-", "bsc-computer-science"), ("sw", "BSW and MSW", ("bsw-", "msw-"), "bsw"),
 ("cse", "B.Tech CSE", "btech-cse-", "btech-computer-science-engineering"), ("civil", "B.Tech Civil", "btech-civil-", "btech-civil-engineering"),
 ("mech", "B.Tech Mechanical", "btech-mechanical-", "btech-mechanical-engineering"), ("eee", "B.Tech EEE", "btech-eee-", "btech-electrical-electronics-engineering"),
 ("ece", "B.Tech ECE", "btech-ece-", "btech-electronics-communication-engineering"),
 ("dcomp", "Diploma Computer", "diploma-computer-engineering-", "diploma-computer-engineering"), ("dmech", "Diploma Mechanical", "diploma-mechanical-engineering-", "diploma-mechanical-engineering"),
 ("dciv", "Diploma Civil", "diploma-civil-engineering-", "diploma-civil-engineering"), ("dwp", "EEE for Professionals", "diploma-eee-working-professionals-", "diploma-eee-working-professionals"),
 ("deee", "Diploma EEE", "diploma-eee-", "diploma-electrical-electronics-engineering"), ("dauto", "Diploma Automobile", "diploma-automobile-engineering-", "diploma-automobile-engineering"),
]
# pages 28-54 of the courses copy are base programmes, everything else is a combination
BASE = {u for u, p in COURSE.items() if p.raw["doc"] == 1}
COMBO = {}
for u in COURSE:
    if u in BASE: continue
    for g in GROUPS:
        if u.startswith(g[2]): COMBO[u] = g; break
    else: raise SystemExit("no group for " + u)
def base_of(u):
    if u.startswith("msw-"): return "msw"
    if "-hons-" in u: return u.split("-")[0] + "-honours"
    if u.startswith("bsc-cyber-forensics-"): return "bsc-cyber-forensics"
    return COMBO[u][3]
def combos_for(base):
    direct = [u for u in COMBO if base_of(u) == base]
    if base in ("bsc-cyber-forensics",): direct += [u for u in COMBO if COMBO[u][0] == "bsc" and u not in direct]
    return direct
def addon_name(u):
    n = COURSE[u].name
    return n.split(" with ", 1)[1] if " with " in n else n
