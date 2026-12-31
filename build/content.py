# -*- coding: utf-8 -*-
"""
Content layer for the 2027-28 copy.
build/content.json is produced from the two content PDFs by build/import_pdf.py.
This module turns each page of that copy into page objects and HTML blocks.
"""
import json, os, re, html

HERE = os.path.dirname(os.path.abspath(__file__))
RAW = json.load(open(os.path.join(HERE, "content.json"), encoding="utf-8"))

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

# real photographs, from the college newsletter (Chronicles 2025) and Instagram; everything else is illustrative
REAL = {"campus": "Jai Bharath campus",
        "lecture": "Expert talk on AI",
        "computing": "Computer lab",
        "management": "MBA students",
        "auditorium": "MBA welcome programme",
        "artsfest": "Onam celebration",
        "campuslife": "Student life",
        "placement": "Graduation day",
        "finance": "Union Budget talk",
        "analytics": "Power BI masterclass",
        "logistics": "Industrial visit",
        "gate": "Main gate",
        "convocation": "Graduation day",
        "atrium": "College lobby",
        "kif": "Kerala Innovation Festival",
        "nipm": "NIPM student chapter",
        "newyear": "New Year celebration",
        "christmas": "Christmas celebration",
        "outbound": "Outbound training",
        "ngil": "Industrial visit, NGIL",
        "nssgroup": "NSS camp",
        "nssteam": "NSS camp",
        "nsscamp": "NSS camp",
        "nipmcert": "NIPM student chapter", "achievers": "HR Symposium 2K26", "seminarhall": "HR Symposium 2K26", "symposium": "HR Symposium 2K26",
        "dance": "HR Symposium 2K26", "lasquadra": "La Squadra outbound camp", "launch": "Christmas at La Squadra", "alumnimeet": "Alumni at La Squadra",
        "studio": "Studio visit", "hrconclave": "HR Conclave volunteers",
        # from the School of Management Studies posts on LinkedIn, 2025-26
        "iimk": "Visit to IIM Kozhikode", "bangalore": "Industry immersion, Bengaluru", "tvs": "Industry visit, TVS Motor", "immersion": "Industry immersion, Bengaluru", "nitta": "Industrial visit, Nitta Gelatin", "ictt": "Supply chain study visit", "logisticssdp": "Logistics development programme", "simulation": "Finance simulation session", "finquest": "FINQUEST 10X launch", "masterclass": "Entrepreneurship masterclass", "softskills": "Soft skills training", "grooming": "Dining etiquette session, Kochi", "budget": "Union Budget review, Kochi", "conclave26": "HR Conclave 2026", "hrpanel": "HR Symposium 2K26 panel", "sympogroup": "HR Symposium 2K26", "nipmhall": "NIPM student chapter", "passingout": "MBA passing out ceremony", "synerix": "Synerix 2K26 management fest", "synerixdance": "Synerix 2K26", "conquest": "Conquest 2K26 outbound training", "conquestgame": "Conquest 2K26 team game", "ethnic": "Ethnic Day", "onam26": "Onam celebration 2026", "flavoura": "Flavoura '26 music", "flavourafood": "Flavoura '26 food stall"}
# photos that are not 16:9
WHOLE = {"campus", "stages", "nipmcert", "achievers", "studio", "alumnimeet", "community"}      # groups are shown uncropped
DIM = {k: tuple(v) for k, v in json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "photos.json"))).items()}      # full size of every photo; -md is 1280 and -sm 800 wide
# photos chosen by hand: page -> heading -> photo; every page tells its own story
HAND = {
 "": {"Programmes After Class 10, Plus Two and Graduation": "stages", "How We Teach": "simulation", "Student Life at Jai Bharath": "synerix", "admissions team": "counsel"},
 "about": {"How we teach": "masterclass", "Our six institutions": "sympogroup", "Meet the Admissions team": "admission", "admissions team": "counsel"},
 "institutions/engineering": {"About the college": "evlab", "Learning environment": "ecelab", "Career readiness and placements": "placement", "Careers after B.Tech": "mentor", "Campus and student life": "techfest", "Admission 2027-28": "stages", "admissions team": "counsel"},
 "institutions/arts-and-science": {"About the college": "library", "Why choose the Arts and Science College": "convocation", "Learning approach": "bbaproject", "Skills graduates gain": "bbapresent", "Careers and further study": "commerce",
    "Placement support": "mentor", "Campus and student life": "artsfest", "Admission 2027-28": "admission", "admissions team": "counsel"},
 "institutions/management-studies": {"About the school": "iimk", "Career-focused add-ons": "finquest", "Why choose the School of Management Studies": "bangalore", "How the MBA is taught": "simulation", "BBA pathways": "bbapresent",
    "Skills graduates gain": "conquestgame", "Careers after management programmes": "tvs", "Placement support": "grooming", "Campus and student life": "synerix", "Admission 2027-28": "alumnimeet", "admissions team": "counsel"},
 "institutions/social-work": {"About the school": "community", "Career-focused add-on": "mentor", "What you will study": "library", "Skills graduates gain": "nsscamp", "Careers after social work": "foodcheck", "Community and service": "nssteam",
    "Placement support": "placement", "Campus and student life": "campuslife", "Admission 2027-28": "stages", "admissions team": "counsel"},
 "institutions/polytechnic": {"About the college": "cnc", "Why choose a polytechnic diploma": "automation", "Learning approach": "evlab", "Skills diploma graduates gain": "inspection", "Careers after a diploma": "ecelab",
    "Placement support": "mentor", "Campus and student life": "sports", "Admission 2027-28": "stages", "admissions team": "counsel"},
 "institutions/para-medicals": {"About the institute": "medlab", "What a health inspector does": "foodcheck", "Why choose this programme": "gate", "What you will learn": "medsci", "Skills graduates gain": "community", "Career pathways": "mentor",
    "Learning approach": "library", "Placement and career support": "placement", "Campus and student life": "nssgroup", "Admission 2027-28": "stages", "admissions team": "counsel"},
}
hand = {}      # the entry of the page being built

def srcset(key, sizes):
    """Three widths of a photo, so every screen gets a sharp one."""
    b = f"/assets/img/photos/{key}"
    return f'srcset="{b}-sm.webp 800w, {b}-md.webp 1280w, {b}.webp {DIM[key][0]}w" sizes="{sizes}"'

def photo(key, cls="", small=False, eager=False, tag=True):
    w, h = DIM[key]
    c = cls.split()
    sizes = "(max-width:760px) 100vw, 640px" if small else "(max-width:760px) 150vw, 1000px" if "tall" in c and "whole" not in c else "(max-width:760px) 110vw, 960px"
    return (f'<figure class="photo {cls}"><img src="/assets/img/photos/{key}-md.webp" {srcset(key, sizes)} alt="{html.escape(PHOTOS[key], quote=True)}" width="{w}" height="{h}"'
            f'{"" if eager else " loading=" + chr(34) + "lazy" + chr(34)} decoding="async">'
            f'{"<figcaption>" + REAL.get(key, "Illustrative image") + "</figcaption>" if tag else ""}</figure>')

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

# photo that fits a heading, by keyword
WORDS = [("why ", "campus"), ("cyber forensic", "forensics"), ("cyber", "cybersecurity"), ("internet of things", "iot"), ("artificial intelligence", "datascience"), ("computer", "appdev"), ("bca", "mcalab"), ("civil", "civil"), ("mechanical", "cnc"),
 ("automobile", "automobile"), ("electronics and comm", "network"), ("electrical", "electrical"), ("eee for", "electrical"), ("college of engineering", "evlab"), ("engineering", "robotics"), ("arts and science", "library"), ("b.com", "finance"),
 ("commerce", "finance"), ("shipping", "logistics"), ("business analytics", "analytics"), ("marketing", "marketing"), ("finance", "finance"), ("human resources", "admission"), ("operations", "logistics"), ("psychology", "psychology"),
 ("management studies", "management"), ("management", "management"), ("bba", "management"), ("mba", "management"), ("social work", "socialwork"), ("polytechnic", "polytechnic"), ("medical", "medlab"), ("health", "health"),
 ("library", "library"), ("hostel", "hostel"), ("rooms", "hostel"), ("mess", "campuslife"), ("transport", "transport"), ("routes", "transport"), ("day scholar", "transport"), ("location", "transport"), ("reach", "transport"), ("sport", "sports"),
 ("arts fest", "artsfest"), ("cultural", "artsfest"), ("celebration", "christmas"), ("jb fest", "techfest"), ("festival", "techfest"), ("innovation", "kif"), ("technology", "robotics"), ("entrepreneur", "robotics"), ("nss", "nssgroup"), ("outreach", "nssgroup"),
 ("community", "nssgroup"), ("auditorium", "auditorium"), ("workshop", "auditorium"), ("laborator", "computing"), ("industrial", "ngil"), ("internship", "logistics"), ("placement", "placement"), ("career", "placement"), ("launch", "placement"),
 ("counsel", "psychology"), ("wellbeing", "psychology"), ("mentor", "admission"), ("parent", "admission"), ("famil", "admission"), ("admissions team", "admission"), ("leadership", "achievers"), ("teach", "lecture"), ("learn", "lecture"),
 ("approval", "library"), ("academic", "library"), ("student", "campuslife"), ("club", "campuslife"), ("alumni", "convocation"), ("campus", "campus"), ("six institutions", "gate"), ("vision", "gate"), ("mission", "nssgroup")]
POOL = ["campus", "lecture", "library", "campuslife", "mcalab", "management", "gate", "convocation", "atrium", "kif", "auditorium", "newyear", "techfest", "nssgroup", "placement", "admission", "artsfest", "sports", "robotics", "polytechnic", "analytics", "iot", "civil", "finance", "cnc", "datascience", "network", "marketing", "logistics", "automation", "electrical", "automobile", "hostel", "transport", "health", "psychology", "socialwork"]
def wanted(title): return next((v for k, v in WORDS if k in title.lower()), None)
def fit(title, used, pool=(), keep=()):
    t = title.lower()
    for k, v in WORDS:
        if k in t and v not in used: used.add(v); return v
    for v in list(pool) + POOL:
        if v not in used and v not in keep: used.add(v); return v
    used.clear(); return fit(title, used, pool)

PHOTO_CARDS = {"Our Six Institutions", "Why Students Choose Jai Bharath", "Areas of Expertise", "Departments and Programme Areas", "Branches in detail", "The six diplomas", "MBA specialisations", "Programme highlights", "Placement support by stream", "Specialisations", "Programmes Offered"}

PICKED = {"Why Students Choose Jai Bharath", "Areas of Expertise", "Departments and Programme Areas"}
# photos chosen by hand for the home page cards
PICK = {"A course for every stage": "pathway", "Six institutions, one campus": "campus", "Career-focused add-ons": "aviation", "Career guidance from the first year": "admission",
        "Mentors who follow your progress": "mentor", "A place to build ideas": "incubator", "Life on campus": "artsfest", "A 25-year record": "convocation",
        "Computer Science and Artificial Intelligence": "datascience", "Cyber Security and Digital Forensics": "cybersecurity", "Core Engineering": "automation",
        "Electronics, Communication and Internet of Things": "ecelab", "Management, Commerce and Finance": "commerce", "Aviation, Logistics and Digital Marketing": "logistics",
        "Social Work and Psychology": "nssgroup", "Public Health": "foodcheck",
        "Computer Science and Engineering": "appdev", "Artificial Intelligence and Machine Learning": "ailab", "Cyber Security and Internet of Things": "iot", "Civil Engineering": "civil",
        "Mechanical Engineering": "cnc", "Electrical and Electronics Engineering": "electrical", "Electronics and Communication Engineering": "network", "Management Studies": "bbapresent",
        "Commerce": "finance", "Computer Applications": "mcalab", "Computer Science and Cyber Forensics": "forensics", "Psychology": "psychology", "Social Work": "community",
        "Polytechnic Diplomas": "inspection", "Health Sciences": "health"}

def cards(items, full, numbered=False, photos=False):
    """items: (title, [html paragraphs])"""
    out, seen = [], set()
    for i, (t, ps) in enumerate(items):
        n = f'<span class="kn">{i+1:02d}</span>'
        body = "".join(f"<p>{p}</p>" for p in ps)
        if photos: out.append(f'<div class="kcard pk">{photo(PICK.get(clean(t).rstrip(".")) if photos == "pick" else fit(t, seen), small=True)}<div class="pkb">{n}<div><h3>{esc(clean(t))}</h3>{body}</div></div></div>'); continue
        out.append(f'<div class="kcard">{n}<div><h3>{esc(clean(t))}</h3>{body}</div></div>')
    return f'<div class="kgrid {cols_class(len(items), full, photos)}{" steps" if numbered else ""}">{"".join(out)}</div>'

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

def items_html(b, full, photos=False):
    ls = [lead(x) for x in b["items"]]
    if all(l and l[1] for l in ls):
        return cards([(l[0], [title_case_first(fmt(l[1]))]) for l in ls], full, b["k"] == "ol", photos)
    if b["k"] == "ol": return '<ol class="apply-steps">' + "".join(f"<li><span>{fmt(x)}</span></li>" for x in b["items"]) + "</ol>"
    return '<ul class="ticks">' + "".join(f"<li><span>{fmt(x)}</span></li>" for x in b["items"]) + "</ul>"

def render(blocks, full=False, photos=False):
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
def bands(sections, label, pics, start=1, first_alt=False, faq_btns="", seen=None):
    """Full-width bands for a list of sections. No half-empty rows: text pairs with a photo or with other text."""
    pics, out, i, n, alt, flip = list(pics), [], 0, start, first_alt, False
    seen = set() if seen is None else seen
    keep = {wanted(h) for h, _ in sections}       # photos that a later heading asks for by name
    seen.update(hand.values())
    def pic(title): return hand[title] if title in hand else fit(title, seen, pics, keep)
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
        k_ = pic(h); f = f'<div class="reveal">{photo(k_, "tall whole" if k_ in WHOLE else "tall")}</div>'
        band(f'<div class="split psplit" id="{slug(h)}">{t + f if flip else f + t}</div>')
    while i < len(sections):
        h, bl = sections[i]; k = kind(bl)
        if k == "faq":
            j = i
            while j < len(sections) and kind(sections[j][1]) == "faq": j += 1
            if j - i > 1:       # several question groups in a row: one titled photo per group
                rows = "".join(f'<div class="faq-layout wide" id="{slug(a)}"><div class="faq-side">{photo(pic(a))}<div>{eb()}<h2>{esc(a)}</h2></div></div><div>{render(b)}</div></div>' for a, b in sections[i:j])
                band(f'<div class="faq-groups">{rows}</div>'); i = j; continue
            panel = f'<aside class="faq-side">{photo(pic("admissions team"))}<div><h3>Still have a question?</h3><p>Our admissions team can answer it.</p>{faq_btns}</div></aside>'
            band(f'<div id="{slug(h)}"><div class="sec-head reveal">{eb()}<h2>{esc(h)}</h2></div><div class="faq-layout wide">{panel}<div>{render(bl)}</div></div></div>'); i += 1; continue
        if k == "text":
            j = i
            while j < len(sections) and kind(sections[j][1]) == "text" and size(sections[j][1]) < 900: j += 1
            run = sections[i:j]
            if len(run) >= 2:
                three = len(run) % 3 != 1 and len(run) > 2 and max(size(b) for _, b in run) < 420
                cells = [f'<article class="tcard reveal" id="{slug(a)}">{photo(pic(a), small=True)}<div class="tb">{eb()}<h2>{esc(a)}</h2>{render(b)}</div></article>' for a, b in run]
                # an unfilled slot is completed with a photo tile
                if len(cells) % (3 if three else 2): cells.insert(1, photo(pic("campus"), "tile reveal"))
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
        band(f'<div id="{slug(h)}">{hd}{render(rest or intro, True, "pick" if h in PICKED else h in PHOTO_CARDS)}</div>', dark); i += 1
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

def pics_for(u):
    """Main and supporting photos for a course URL."""
    base = {"bba": "bbapresent", "bba-ktu": "bbaproject", "bba-hon": "marketing", "bca": "appdev", "bcom": "finance", "bsc-computer": "datascience", "bsc-cyber": "forensics", "bsc-psy": "psychology", "bsc": "computing",
            "bsw": "socialwork", "msw": "community", "mba-ship": "logistics", "mba": "management", "mca": "mcalab",
            "btech-artificial": "ailab", "btech-ai": "ailab", "btech-cse-internet": "iot", "btech-cse-cyber-security": "cybersecurity", "btech-computer": "appdev", "btech-cse": "appdev",
            "btech-civil": "civil", "btech-mech": "cnc", "btech-electrical": "electrical", "btech-eee": "electrical", "btech-electronics": "iot", "btech-ece": "iot",
            "diploma-computer": "network", "diploma-mech": "polytechnic", "diploma-civil": "civil", "diploma-cyber": "forensics", "diploma-e": "electrical", "diploma-auto": "automobile",
            "diploma-health": "health", "lateral": "polytechnic"}
    b = next(v for k, v in sorted(base.items(), key=lambda x: -len(x[0])) if u.startswith(k))
    add = None
    if u in COMBO:
        tail = u
        for k, v in [("robotics-cyber", "robotics"), ("robotics", "automation"), ("industrial-automation", "automation"), ("cloud", "network"), ("networking", "network"), ("cybersecurity", "cybersecurity"),
                     ("forensics", "forensics"), ("digital-marketing", "marketing"), ("banking", "finance"), ("aviation", "aviation"), ("logistics", "logistics"), ("cma", "finance"), ("acca", "finance"),
                     ("analytics", "analytics"), ("qa-qc", "inspection"), ("cnc", "cnc"), ("mep", "civil"), ("building", "civil"), ("data-science", "datascience")]:
            if k in tail: add = v; break
    extra = {"bbapresent": "analytics", "bbaproject": "analytics", "marketing": "analytics", "mcalab": "network", "community": "nssgroup", "ailab": "datascience", "appdev": "network", "network": "appdev", "computing": "network", "finance": "analytics", "management": "analytics", "socialwork": "nssgroup", "psychology": "library", "forensics": "cybersecurity", "cybersecurity": "network",
             "datascience": "computing", "iot": "robotics", "civil": "lecture", "cnc": "automation", "electrical": "automation", "automobile": "polytechnic", "polytechnic": "cnc", "health": "library", "logistics": "management"}
    main = add or b
    second = b if add and b != add else extra.get(b, "library")
    if second == main: second = "lecture"
    return [main, second, "placement"]

# photos for the practical work and industry sections of a course page, different from the ones already on it
WORK = {"bbapresent": ["simulation", "nitta"], "bbaproject": ["masterclass", "tvs"], "mcalab": ["appdev", "datascience"], "community": ["socialwork", "nssteam"], "ailab": ["analytics", "robotics"], "appdev": ["mcalab", "datascience"], "computing": ["appdev", "network", "datascience"], "datascience": ["analytics", "appdev"], "network": ["ecelab", "appdev"], "cybersecurity": ["appdev", "forensics"], "forensics": ["appdev", "network"],
        "management": ["simulation", "tvs"], "finance": ["finquest", "budget"], "analytics": ["commerce", "appdev"], "marketing": ["commerce", "incubator"], "logistics": ["ictt", "logisticssdp"], "aviation": ["mentor", "logistics"],
        "iot": ["ecelab", "network"], "robotics": ["ecelab", "incubator"], "electrical": ["ecelab", "inspection"], "automation": ["ecelab", "inspection"], "cnc": ["polytechnic", "inspection"], "polytechnic": ["inspection", "automation"],
        "automobile": ["cnc", "inspection"], "civil": ["inspection", "incubator"], "inspection": ["cnc", "ngil"], "socialwork": ["nssteam", "mentor"], "psychology": ["mentor", "socialwork"], "health": ["foodcheck", "medsci"]}
def work_pics(u):
    used = pics_for(u); pool = [*WORK.get(used[0], []), *WORK.get(used[1], []), "ngil", "incubator", "mentor"]
    out = []
    for k in pool:
        if k not in used and k not in out: out.append(k)
    return out[:2]


# ------------------------------------------------------------------ no photo twice on a page
TOPICS = ["appdev mcalab ailab datascience cybersecurity network forensics iot ecelab robotics incubator automation",
          "cnc polytechnic automobile evlab inspection automation electrical civil ecelab robotics",
          "finance commerce bbapresent bbaproject analytics marketing management logistics ngil hrconclave studio mentor aviation nipmcert simulation masterclass",
          "health medlab medsci foodcheck", "socialwork community nssteam nssgroup psychology",
          "campuslife artsfest christmas newyear dance lasquadra launch alumnimeet outbound sports techfest kif studio nssgroup",
          "library lecture auditorium seminarhall symposium pathway mentor bbaproject masterclass softskills sympogroup", "admission counsel stages mentor pathway",
          "placement achievers hrconclave convocation nipmcert ngil management alumnimeet softskills nipmhall", "campus gate atrium symposium seminarhall auditorium"]
TOPICS = [t.split() for t in TOPICS]
SPARE = "softskills sympogroup masterclass stages pathway atrium achievers symposium seminarhall nipmcert hrconclave lasquadra kif dance outbound newyear alumnimeet launch studio incubator mentor commerce evlab bbaproject auditorium christmas gate convocation artsfest campuslife nssteam".split()
EVENT = set("iimk bangalore tvs immersion nitta ictt logisticssdp finquest grooming budget conclave26 hrpanel passingout synerix synerixdance conquest conquestgame ethnic onam26 flavoura flavourafood".split())      # one-off events, placed by hand only
NAMED = {"library": "librar", "hostel": "hostel", "transport": "transport|bus", "sports": "sport", "campus": "building", "health": "health", "finance": "financ|bank|commerce|account"}
FIG = re.compile(r'<figure class="photo[^"]*"><img src="/assets/img/photos/([\w-]+?)-md\.webp".*?</figure>', re.S)
shown = {}                      # how many pages of each kind already use a photo

def swap(fig, a, b):
    fig = fig.replace(f"/photos/{a}-", f"/photos/{b}-").replace(f"/photos/{a}.webp", f"/photos/{b}.webp").replace(f".webp {DIM[a][0]}w", f".webp {DIM[b][0]}w")
    fig = re.sub(r'alt="[^"]*" width="\d+" height="\d+"', lambda m: f'alt="{html.escape(PHOTOS[b], quote=True)}" width="{DIM[b][0]}" height="{DIM[b][1]}"', fig, count=1)
    return re.sub(r"<figcaption>.*?</figcaption>", lambda m: "<figcaption>" + REAL.get(b, "Illustrative image") + "</figcaption>", fig, count=1)

# event photos placed by the heading that follows the photo
PLACE = {
 "": {"Commerce": "finquest", "Student achievements": "synerixdance", "Clubs and campus life": "onam26", "Leadership and Quality": "nipmhall", "Campus gallery": "flavoura", "Latest from campus": "bangalore"},
 "about": {"Our Commitment to Career": "tvs", "Our Commitment to Innovation": "synerix", "Our Commitment to Community": "onam26", "Why Families Trust": "passingout", "Approvals and affiliations": "nipmhall"},
 "about/messages": {"Message from the Academic": "iimk"},
 "campus/campus-life": {"Student achievements": "synerix", "Workshops and seminars": "softskills", "Industrial visits": "nitta", "Annual arts fest": "synerixdance", "Cultural programmes": "onam26", "NSS and community": "nssteam", "Clubs and student groups": "flavoura", "Personality development": "conquestgame", "Why campus life matters": "conquest", "Student voice": "ethnic", "Still have": "flavourafood"},
 "campus/facilities": {"Auditoriums and seminar": "logisticssdp", "Visit the campus": "sympogroup"},
 "campus/hostel-and-transport": {"Mess and food": "flavourafood"},
 "campus/news-and-events": {"Stay updated": "conclave26"},
 "placements": {"Placement Support": "tvs", "100% Placement": "grooming", "Companies Where": "immersion", "The People Behind": "softskills", "Internships and": "nitta", "Alumni Network": "passingout", "The Career Enhancement": "conquestgame", "Still have": "iimk"},
 "student-welfare": {"Our commitment": "conquest", "Career guidance": "grooming", "Inclusion": "ethnic", "Mentoring": "masterclass", "Scholarships and": "budget", "Still have": "flavoura"},
 "institutions/arts-and-science": {"Campus and student life": "onam26"},
 "institutions/management-studies": {"Shipping and Logistics": "ictt", "Human Resources": "hrpanel", "Finance": "budget", "Still have": "conclave26"},
}
def place(path, doc):
    want = dict(PLACE.get(path, {})); skip = set(FIG.findall(doc)); out = []; pos = 0
    for m in list(FIG.finditer(doc)):
        h = re.search(r"<h[23][^>]*>(.*?)</h[23]>", doc[m.end():m.end() + 600], re.S)
        h = re.sub(r"<[^>]+>", "", h.group(1)).strip() if h else ""
        t = next((t for t in want if h == t or h.startswith(t) and len(t) > 9), None)
        if t is None or FIG.search(doc[m.end():m.end() + 600].split("<h2")[0].split("<h3")[0]): continue
        k = want.pop(t)
        if k in skip: continue
        out += [doc[pos:m.start()], swap(m.group(0), m.group(1), k)]; pos = m.end()
    if want: print("not placed", path, want)
    return "".join(out) + doc[pos:]

def vary(path, doc):
    """Give every photo box on a page its own photo, and stop one photo from filling the whole site."""
    kind = shown.setdefault("course" if path.startswith("courses/") else "page", {}); cap = 9 if path.startswith("courses/") else 5
    spans = [m.span() for m in re.finditer(r'<a class="(?:cc-img|fcard|xcard)\b.*?</a>|<article class="xcard\b.*?</article>', doc, re.S)]      # course cards keep the photo of their course
    cards = {k for a, b in spans for k in re.findall(r'<img src="/assets/img/photos/([\w-]+?)(?:-md|-sm)?\.webp', doc[a:b])}
    figs = [m for m in FIG.finditer(doc) if not any(a < m.start() < b for a, b in spans)]; keys = [m.group(1) for m in figs]; used = set(); out = []; pos = 0
    for i, m in enumerate(figs):
        k = m.group(1); near = re.sub(r"<[^>]+>", " ", doc[max(0, m.start() - 500):m.start()] + doc[m.end():m.end() + 260]).lower()
        named = k in EVENT or k in NAMED and re.search(NAMED[k], near)
        if k in used or (i and not named and kind.get(k, 0) >= cap):
            free = lambda c: c not in used and c not in keys[i + 1:]
            near_ = [c for t in TOPICS if k in t for c in t if free(c)]
            pick = [c for c in near_ if c not in cards] or near_ or ([c for c in SPARE if free(c)] if k in used else [])
            if pick: k = min(pick, key=lambda c: kind.get(c, 0))
        used.add(k); out += [doc[pos:m.start()], m.group(0) if k == m.group(1) else swap(m.group(0), m.group(1), k)]; pos = m.end()
    for k in used: kind[k] = kind.get(k, 0) + 1
    return "".join(out) + doc[pos:]


# course cards: when one photo would repeat in a list, the next card takes the closest other photo of the same field
FIELD = {k: v.split() for k, v in {"finance": "finance commerce analytics bbaproject bbapresent", "commerce": "commerce finance analytics bbaproject", "analytics": "analytics datascience commerce bbaproject", "marketing": "marketing studio bbapresent",
         "management": "management bbaproject nipmcert ngil hrconclave", "logistics": "logistics ngil management", "bbapresent": "bbapresent bbaproject commerce", "bbaproject": "bbaproject bbapresent commerce",
         "automation": "automation robotics ecelab electrical evlab iot polytechnic cnc", "robotics": "robotics automation ailab iot", "cnc": "cnc polytechnic inspection automation", "polytechnic": "polytechnic cnc inspection", "inspection": "inspection cnc polytechnic civil ecelab",
         "civil": "civil inspection", "electrical": "electrical ecelab evlab automation", "automobile": "automobile evlab polytechnic", "iot": "iot ecelab robotics", "ecelab": "ecelab iot electrical", "network": "network cybersecurity appdev iot mcalab",
         "cybersecurity": "cybersecurity network forensics mcalab appdev", "forensics": "forensics cybersecurity mcalab appdev", "datascience": "datascience ailab analytics mcalab", "appdev": "appdev mcalab network", "mcalab": "mcalab appdev datascience", "ailab": "ailab datascience robotics",
         "socialwork": "socialwork community nssteam", "community": "community socialwork nssteam", "computing": "computing mcalab appdev"}.items()}
CARD = re.compile(r'<a class="(?:cc-img|xcard)\b.*?</a>|<article class="xcard\b.*?</article>', re.S)
def vary_cards(doc):
    seen = {}
    for k in FIG.findall(CARD.sub("", doc)): seen[k] = seen.get(k, 0) + 1
    def f(m):
        k = re.search(r'<img src="/assets/img/photos/([\w-]+?)(?:-md|-sm)?\.webp', m.group(0))
        if not k: return m.group(0)
        k = k.group(1); b = min(FIELD.get(k, [k]), key=lambda c: seen.get(c, 0)); seen[b] = seen.get(b, 0) + 1
        return m.group(0) if b == k else swap(m.group(0), k, b)
    return CARD.sub(f, doc)
