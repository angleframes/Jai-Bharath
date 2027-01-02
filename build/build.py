# -*- coding: utf-8 -*-
"""
Static site generator for the Jai Bharath website.
Run:  python3 build/build.py      (from the website folder)
Output: one index.html per page, linked with relative paths so it works
        from a local web server or straight from the file system.
"""
import copy, json, os, re, html, sys
sys.path.insert(0, os.path.dirname(__file__))
from courses import COURSES, BY
from placed import PLACED
import content as C2
import photo_map as PM
from content import photo, SITE, COURSE, COMBO, GROUPS

import time
VER = int(time.time())
ROOT = os.path.abspath(os.path.join(os.path.dirname(__file__), ".."))
PAGES = []

# ------------------------------------------------------------------ URL structure of the 2027-28 copy
# Pages below are still written with their first-version paths; MOVED maps them to the live URL.
SLUG_MOVED = {
 "btech-ai-ml": "btech-artificial-intelligence-machine-learning", "btech-computer-science": "btech-computer-science-engineering",
 "btech-cse-iot": "btech-cse-internet-of-things", "btech-civil": "btech-civil-engineering", "btech-mechanical": "btech-mechanical-engineering",
 "btech-eee": "btech-electrical-electronics-engineering", "btech-ece": "btech-electronics-communication-engineering",
 "diploma-mechanical": "diploma-mechanical-engineering", "diploma-civil": "diploma-civil-engineering", "diploma-automobile": "diploma-automobile-engineering",
 "diploma-cyber-forensics": "diploma-cyber-forensics-information-security", "diploma-eee": "diploma-electrical-electronics-engineering"}
MOVED = {"admissions": "admission/how-to-apply", "scholarships": "admission/scholarships", "pay-fees": "admission/pay-fees", "faq": "admission/faq",
 "courses": "academics/all-courses", "facilities": "campus/facilities", "hostel-transport": "campus/hostel-and-transport",
 "campus-life": "campus/campus-life", "gallery": "campus/gallery", "news": "campus/news-and-events",
 "courses/btech-cse-cybersecurity": "courses/btech-cse-cyber-security"}
MOVED.update({"courses/" + a: "courses/" + b for a, b in SLUG_MOVED.items()})
APP_FEE = "₹1,000"     # application fee; the amount and the coupon also sit on the payment form
for c in COURSES:
    c["slug"] = SLUG_MOVED.get(c["slug"], c["slug"]); BY[c["slug"]] = c
def live(path): return MOVED.get(path, path)

# ------------------------------------------------------------------ icons
I = {
 "arrow": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M5 12h14M13 6l6 6-6 6"/></svg>',
 "phone": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 16.9v3a2 2 0 0 1-2.2 2 19.8 19.8 0 0 1-8.6-3.1 19.5 19.5 0 0 1-6-6A19.8 19.8 0 0 1 2.1 4.2 2 2 0 0 1 4.1 2h3a2 2 0 0 1 2 1.7c.1.9.4 1.8.7 2.7a2 2 0 0 1-.5 2.1L8 9.8a16 16 0 0 0 6 6l1.3-1.3a2 2 0 0 1 2.1-.4c.9.3 1.8.6 2.7.7a2 2 0 0 1 1.7 2z"/></svg>',
 "mail": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="4" width="20" height="16" rx="2"/><path d="m22 7-10 6L2 7"/></svg>',
 "pin": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M20 10c0 6-8 12-8 12S4 16 4 10a8 8 0 0 1 16 0z"/><circle cx="12" cy="10" r="3"/></svg>',
 "wa": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M17.5 14.4c-.3-.1-1.8-.9-2-1-.3-.1-.5-.1-.7.1-.2.3-.8 1-.9 1.2-.2.2-.3.2-.6.1-.3-.1-1.3-.5-2.4-1.5-.9-.8-1.5-1.8-1.7-2.1-.2-.3 0-.5.1-.6l.4-.5c.2-.2.2-.3.3-.5.1-.2 0-.4 0-.5l-.9-2.2c-.2-.6-.5-.5-.7-.5h-.6c-.2 0-.5.1-.8.4-.3.3-1 1-1 2.5s1.1 2.9 1.2 3.1c.1.2 2.1 3.2 5.1 4.5.7.3 1.3.5 1.7.6.7.2 1.4.2 1.9.1.6-.1 1.8-.7 2-1.4.2-.7.2-1.3.2-1.4-.1-.1-.3-.2-.6-.3zM12 21.8c-1.8 0-3.5-.5-5-1.4l-.4-.2-3.7 1 1-3.6-.2-.4A9.8 9.8 0 1 1 12 21.8zM20.5 3.5A11.8 11.8 0 0 0 1.9 17.7L.2 24l6.4-1.7A11.8 11.8 0 0 0 20.5 3.5z"/></svg>',
 "info": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><circle cx="12" cy="12" r="10"/><path d="M12 16v-4M12 8h.01"/></svg>',
 "check": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round" stroke-linejoin="round"><path d="M20 6 9 17l-5-5"/></svg>',
 "x": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2.5" stroke-linecap="round"><path d="M18 6 6 18M6 6l12 12"/></svg>',
 "search": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round"><circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/></svg>',
 "cpu": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><path d="M9 1v3M15 1v3M9 20v3M15 20v3M20 9h3M20 14h3M1 9h3M1 14h3"/></svg>',
 "shield": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/><path d="m9 12 2 2 4-4"/></svg>',
 "chart": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M3 3v18h18"/><path d="m7 15 4-4 3 3 6-6"/></svg>',
 "gear": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="3"/><path d="M19.4 15a1.7 1.7 0 0 0 .3 1.8l.1.1a2 2 0 1 1-2.8 2.8l-.1-.1a1.7 1.7 0 0 0-1.8-.3 1.7 1.7 0 0 0-1 1.5V21a2 2 0 1 1-4 0v-.1a1.7 1.7 0 0 0-1.1-1.5 1.7 1.7 0 0 0-1.8.3l-.1.1a2 2 0 1 1-2.8-2.8l.1-.1a1.7 1.7 0 0 0 .3-1.8 1.7 1.7 0 0 0-1.5-1H3a2 2 0 1 1 0-4h.1a1.7 1.7 0 0 0 1.5-1.1 1.7 1.7 0 0 0-.3-1.8l-.1-.1a2 2 0 1 1 2.8-2.8l.1.1a1.7 1.7 0 0 0 1.8.3H9a1.7 1.7 0 0 0 1-1.5V3a2 2 0 1 1 4 0v.1a1.7 1.7 0 0 0 1 1.5 1.7 1.7 0 0 0 1.8-.3l.1-.1a2 2 0 1 1 2.8 2.8l-.1.1a1.7 1.7 0 0 0-.3 1.8V9a1.7 1.7 0 0 0 1.5 1H21a2 2 0 1 1 0 4h-.1a1.7 1.7 0 0 0-1.5 1z"/></svg>',
 "users": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.9M16 3.1a4 4 0 0 1 0 7.8"/></svg>',
 "heart": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M20.8 4.6a5.5 5.5 0 0 0-7.8 0L12 5.7l-1-1.1a5.5 5.5 0 0 0-7.8 7.8l1 1.1L12 21l7.8-7.5 1-1.1a5.5 5.5 0 0 0 0-7.8z"/></svg>',
 "robot": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="8" width="16" height="12" rx="3"/><path d="M12 4v4M9 14h.01M15 14h.01M2 13v3M22 13v3"/><circle cx="12" cy="3" r="1"/></svg>',
 "rocket": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4.5 16.5c-1.5 1.3-2 5-2 5s3.7-.5 5-2c.7-.8.7-2.1-.1-2.9a2.2 2.2 0 0 0-2.9-.1z"/><path d="m12 15-3-3a22 22 0 0 1 2-4A12.9 12.9 0 0 1 22 2c0 2.7-.8 7.5-6 11a22 22 0 0 1-4 2z"/><path d="M9 12H4s.6-3 2-4c1.6-1.1 5 0 5 0M12 15v5s3-.6 4-2c1.1-1.6 0-5 0-5"/></svg>',
 "badge": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="8" r="6"/><path d="M15.5 13 17 22l-5-3-5 3 1.5-9"/></svg>',
 "route": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><circle cx="6" cy="19" r="3"/><path d="M9 19h8.5a3.5 3.5 0 0 0 0-7h-11a3.5 3.5 0 0 1 0-7H15"/><circle cx="18" cy="5" r="3"/></svg>',
 "book": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20V2H6.5A2.5 2.5 0 0 0 4 4.5z"/><path d="M4 19.5V22h16"/></svg>',
 "spark": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2.1 2.1M16.3 16.3l2.1 2.1M5.6 18.4l2.1-2.1M16.3 7.7l2.1-2.1"/></svg>',
 "building": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="2" width="16" height="20" rx="2"/><path d="M9 22v-4h6v4M8 6h.01M16 6h.01M12 6h.01M12 10h.01M12 14h.01M16 10h.01M16 14h.01M8 10h.01M8 14h.01"/></svg>',
 "bus": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="15" rx="3"/><path d="M3 11h18M7 21v-3M17 21v-3M7 15h.01M17 15h.01"/></svg>',
 "image": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-5-5L5 21"/></svg>',
 "card": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><rect x="2" y="5" width="20" height="14" rx="2"/><path d="M2 10h20"/></svg>',
 "doc": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round"><path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><path d="M14 2v6h6M16 13H8M16 17H8"/></svg>',
 "ig": '<svg viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2"><rect x="2" y="2" width="20" height="20" rx="5"/><circle cx="12" cy="12" r="4"/><path d="M17.5 6.5h.01"/></svg>',
 "in": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M20.4 20.5h-3.6v-5.6c0-1.3 0-3-1.8-3s-2.1 1.4-2.1 2.9v5.7H9.3V9h3.4v1.6c.5-.9 1.6-1.8 3.4-1.8 3.6 0 4.3 2.4 4.3 5.5zM5.3 7.4a2.1 2.1 0 1 1 0-4.2 2.1 2.1 0 0 1 0 4.2zM7.1 20.5H3.6V9h3.5zM22.2 0H1.8C.8 0 0 .8 0 1.7v20.6c0 .9.8 1.7 1.8 1.7h20.4c1 0 1.8-.8 1.8-1.7V1.7C24 .8 23.2 0 22.2 0z"/></svg>',
 "fb": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M24 12a12 12 0 1 0-13.9 11.9v-8.4h-3V12h3V9.4c0-3 1.8-4.7 4.5-4.7 1.3 0 2.7.2 2.7.2v3h-1.5c-1.5 0-2 .9-2 1.9V12h3.4l-.5 3.5h-2.9v8.4A12 12 0 0 0 24 12z"/></svg>',
 "yt": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M23.5 6.2a3 3 0 0 0-2.1-2.1C19.5 3.6 12 3.6 12 3.6s-7.5 0-9.4.5A3 3 0 0 0 .5 6.2 31 31 0 0 0 0 12a31 31 0 0 0 .5 5.8 3 3 0 0 0 2.1 2.1c1.9.5 9.4.5 9.4.5s7.5 0 9.4-.5a3 3 0 0 0 2.1-2.1A31 31 0 0 0 24 12a31 31 0 0 0-.5-5.8zM9.6 15.6V8.4l6.3 3.6z"/></svg>',
 "xx": '<svg viewBox="0 0 24 24" fill="currentColor"><path d="M18.2 2.3h3.4l-7.4 8.4 8.7 11.5h-6.8l-5.3-7-6.1 7H1.3l7.9-9L.8 2.3h7l4.8 6.4zm-1.2 17.9h1.9L7 4.2H5z"/></svg>',
}

def esc(s): return html.escape(s, quote=True)

# ------------------------------------------------------------------ contact data
ADMIT_TEL = "+91 95621 18591"; ADMIT_TEL_L = "+919562118591"
PHONE = "+91 99471 18591"; PHONE_L = "+919947118591"
LAND = "0484 265 5001"; LAND_L = "04842655001"
EMAIL = "admission@jaibharathengg.com"
WA = "+91 75599 99197"; WA_L = "https://wa.me/917559999197"
ADDRESS = "JB Campus, Arackappady, Vengola P.O., Perumbavoor, Ernakulam, Kerala 683556"
MAPS = "https://www.google.com/maps/search/?api=1&query=Jai+Bharath+College+Arackappady+Vengola+Perumbavoor"

# ------------------------------------------------------------------ nav
NAV = [
 ("Home", "/", None),
 ("About", None, [("About Us", "/about"), ("Leadership Messages", "/about/messages"), ("Approvals and Disclosures", "/accreditations"), ("IQAC", "/iqac")]),
 ("Institutions", None, [("College of Engineering and Technology", "/institutions/engineering"), ("Arts and Science College", "/institutions/arts-and-science"),
   ("School of Management Studies", "/institutions/management-studies"), ("School of Social Work", "/institutions/social-work"),
   ("Polytechnic College", "/institutions/polytechnic"), ("Institute of Medical Sciences", "/institutions/para-medicals")]),
 ("Admission", None, [("How to Apply", "/admissions"), ("Apply Online", "/apply"), ("Scholarships", "/scholarships"), ("Pay Fees", "/pay-fees"), ("Admission FAQ", "/faq")]),
 ("Academics", None, [("All Courses", "/courses"), ("Undergraduate", "/courses?level=Undergraduate"), ("Postgraduate", "/courses?level=Postgraduate"),
   ("B.Tech", "/courses?level=B.Tech"), ("Polytechnic", "/courses?level=Polytechnic+Diploma"), ("Health Diploma", "/courses?level=Health+Diploma"), ("Add-on Programmes", "/courses#addons"), ("Lateral Entry", "/courses/lateral-entry")]),
 ("Community", "/community", None),
 ("Student Welfare", "/student-welfare", None),
 ("Campus", None, [("Facilities", "/facilities"), ("Hostel and Transport", "/hostel-transport"), ("Campus Life", "/campus-life"), ("Gallery", "/gallery"), ("News and Events", "/news")]),
 ("Placements", "/placements", None),
 ("Contact", "/contact", None),
]
CARET = '<svg class="caret" viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.8"><path d="m3 4.5 3 3 3-3"/></svg>'

def nav_html(active):
    out = []
    for label, href, sub in NAV:
        if sub:
            on = any(active == h.split("?")[0] or active.startswith(h.split("?")[0] + "/") for _, h in sub if h != "/")
            items = "".join(f'<a href="{h}">{t}</a>' for t, h in sub)
            out.append(f'<li class="{"active" if on else ""}"><button type="button" aria-haspopup="true">{label}{CARET}</button><div class="drop">{items}</div></li>')
        else:
            on = active == href or (href != "/" and active.startswith(href))
            out.append(f'<li class="{"active" if on else ""}"><a href="{href}">{label}</a></li>')
    return "".join(out)

# ------------------------------------------------------------------ shared blocks
COURSE_OPTIONS = "".join(f"<option>{esc(c['name'])}</option>" for c in COURSES)

def enquiry_form(btn="Request a Call Back", course_label="Course interested", compact=False):
    return f'''<form novalidate class="form" data-enquiry="Thank you. Our admissions team will call you.">
  <div class="row2"><div class="field"><label>Name</label><input name="name" required placeholder="Your name" autocomplete="name"></div>
  <div class="field"><label>Mobile number</label><input name="mobile" type="tel" required pattern="[0-9+ ]{{10,15}}" placeholder="10-digit mobile" autocomplete="tel"></div></div>
  <div class="row2"><div class="field"><label>{course_label}</label><select name="course" required><option value="">Select a course</option>{COURSE_OPTIONS}</select></div>
  <div class="field"><label>Place</label><input name="place" placeholder="Your town"></div></div>
  <div class="field"><label>Message</label><textarea name="message" placeholder="Anything you'd like to ask?"{' style="min-height:70px"' if compact else ''}></textarea></div>
  <button class="btn btn-primary" type="submit">{btn} {I["arrow"]}</button>
</form>'''

def closing(title="Your future starts here.", buttons=None, sub=None):
    buttons = buttons or [("Apply Now", "/apply", "primary"), ("Request a Call Back", "#enquiry", "light"), ("WhatsApp Us", WA_L, "light")]
    b = ""
    for i, (t, h, k) in enumerate(buttons):
        if h is None: b += btn(t, "primary" if i == 0 else "light"); continue
        extra = ' data-open="enquiry-modal"' if h == "#enquiry" else (' target="_blank" rel="noopener"' if h.startswith("http") else "")
        b += f'<a class="btn btn-{k}" href="{h}"{extra}>{t} {I["arrow"] if k == "primary" else ""}</a>'
    return f'''<section class="sec-sm"><div class="wrap"><div class="cta-band tech-bg reveal"><span class="glow2"></span>
<span class="eyebrow">Admissions Open 2027–28</span><h2 style="margin-top:.8rem">{title}</h2>{f"<p>{sub}</p>" if sub else ""}<div class="btn-row">{b}</div></div></div></section>'''

ENQUIRY_SECTION = f'''<section class="sec tech-bg enquiry" id="enquiry"><span class="glow2"></span><div class="wrap">
 <div><span class="eyebrow">Enquiry</span><h2 style="margin:.8rem 0 1rem">Request a call back</h2>
 <p>Tell us your course interest and our admissions team will call you.</p>
 <div class="contact-list">
  <a href="tel:{ADMIT_TEL_L}"><span class="i">{I["phone"]}</span><span>Admissions: {ADMIT_TEL}</span></a>
  <a href="mailto:{EMAIL}"><span class="i">{I["mail"]}</span><span>{EMAIL}</span></a>
  <a href="{WA_L}" target="_blank" rel="noopener"><span class="i">{I["wa"]}</span><span>WhatsApp: {WA}</span></a>
  <div><span class="i">{I["pin"]}</span><span>{ADDRESS}</span></div>
 </div></div>
 <div class="glass">{enquiry_form()}</div>
</div></section>'''

def header(active):
    return f'''<div class="topbar"><div class="wrap">
 <span class="pulse"><i></i>Admissions Open 2027–28</span>
 <div class="links"><a href="tel:{ADMIT_TEL_L}">Call {ADMIT_TEL}</a><a class="hide-sm" href="mailto:{EMAIL}">{EMAIL}</a><a class="pay" href="/pay-fees">Pay Fees</a></div>
</div></div>
<header class="header"><div class="wrap">
 <a class="brand" href="/" aria-label="Jai Bharath Group of Educational Institutions — Home"><img src="/assets/img/jb-shield.png" alt="Jai Bharath logo" width="44" height="41"><span><b>Jai Bharath</b><small>Group of Educational Institutions</small></span></a>
 <ul class="nav" id="nav">{nav_html(active)}</ul>
 <div class="header-cta"><a class="btn btn-ghost btn-sm" href="tel:{ADMIT_TEL_L}">{I["phone"]} Call</a><a class="btn btn-primary btn-sm" href="/apply">Apply Now</a>
 <button class="burger" aria-label="Open menu" aria-controls="nav" aria-expanded="false"><span></span></button></div>
</div></header>'''

FOOTER = f'''<footer class="footer"><div class="wrap">
 <div class="f-grid">
  <div class="f-brand"><img src="/assets/img/jb-shield.png" alt="Official Jai Bharath logo"><b>Jai Bharath Group of Educational Institutions</b>
   <div class="tag">Rise Beyond Limits.</div>
   <p>25 Years of Academic Excellence. Established in 2002 and managed by Jai Bharath Educational Foundation, Kochi.</p></div>
  <div><h4>Institutions</h4><ul>
   <li><a href="/institutions/engineering">Jai Bharath College of Engineering and Technology</a></li>
   <li><a href="/institutions/arts-and-science">Jai Bharath Arts and Science College</a></li>
   <li><a href="/institutions/management-studies">Jai Bharath School of Management Studies</a></li>
   <li><a href="/institutions/social-work">Jai Bharath School of Social Work</a></li>
   <li><a href="/institutions/polytechnic">Jai Bharath Polytechnic College</a></li>
   <li><a href="/institutions/para-medicals">Jai Bharath Institute of Medical Sciences</a></li></ul></div>
  <div><h4>Quick links</h4><ul>
   <li><a href="/about">About</a></li><li><a href="/admissions">Admission</a></li><li><a href="/academics">Academics</a></li>
   <li><a href="/community">Community</a></li><li><a href="/student-welfare">Student Welfare</a></li><li><a href="/placements">Placements</a></li>
   <li><a href="/facilities">Campus</a></li><li><a href="/news">News</a></li><li><a href="/iqac">IQAC</a></li><li><a href="/contact">Contact</a></li></ul></div>
  <div><h4>Company</h4><address>
   <span>{ADDRESS}</span>
   <span>Admissions: <a href="tel:{ADMIT_TEL_L}">{ADMIT_TEL}</a></span>
   <span>Phone: <a href="tel:{PHONE_L}">{PHONE}</a> · Landline: <a href="tel:{LAND_L}">{LAND}</a></span>
   <span>Email: <a href="mailto:{EMAIL}">{EMAIL}</a></span>
   <span>Website: <a href="https://www.jaibharathengg.com" target="_blank" rel="noopener">www.jaibharathengg.com</a></span></address></div>
  <div><h4>Connect</h4><div class="socials">
   <a href="https://www.instagram.com/jaibharath.official" target="_blank" rel="noopener">{I["ig"]} Instagram: @jaibharath.official</a>
   <a href="#">{I["in"]} LinkedIn</a>
   <a href="https://www.facebook.com/jaibharath.official" target="_blank" rel="noopener">{I["fb"]} Facebook: @jaibharath.official</a>
   <a href="#">{I["yt"]} YouTube</a>
   <a href="#">{I["xx"]} X</a></div></div>
 </div>
 <div class="f-wordbox" aria-hidden="true"><div class="f-word">RISE BEYOND LIMITS</div></div>
 <div class="f-bottom"><span>© 2026 Jai Bharath Group of Educational Institutions. All rights reserved.</span>
  <div class="legal"><a href="/privacy-policy">Privacy Policy</a><a href="/terms">Terms and Conditions</a><a href="/refund-policy">Refund and Cancellation</a></div></div>
</div></footer>
<nav class="mbar" aria-label="Quick actions"><a href="tel:{ADMIT_TEL_L}">{I["phone"]}Call</a><a href="{WA_L}" target="_blank" rel="noopener">{I["wa"]}WhatsApp</a><a class="apply" href="/apply">{I["arrow"]}Apply Now</a></nav>
<div class="modal" id="enquiry-modal" role="dialog" aria-modal="true" aria-labelledby="enq-t"><div class="modal-box"><button class="modal-close" aria-label="Close">×</button>
 <span class="eyebrow">Enquiry</span><h3 id="enq-t" style="margin-top:.5rem">Request a Call Back</h3><p>Tell us your course interest and our admissions team will call you.</p>{enquiry_form(compact=True)}</div></div>
<div class="toast" id="toast" role="status" aria-live="polite"><i>✓</i><span></span></div>'''

def page(path, title, meta, body, kw="", noindex=False, canonical=None, active=None, enquiry=True, head_extra="", ld=None):
    p = dict(path=live(path), title=title, meta=meta, kw=kw, body=body, noindex=noindex, canonical=canonical,
             active=active or ("/" + path if path else "/"), enquiry=enquiry, head_extra=head_extra, ld=ld or [])
    new = SITE.get(live(path))
    if new:
        p.update(title=new.title, meta=new.meta, kw=new.kw, canonical=None, noindex=False)
        p["ld"] += [faq_ld(new.faqs())] if new.faqs() else []
        if path: p["body"] = expand(live(path), body, new)
    PAGES.append(p)

def crumbs(items):
    parts = ['<a href="/">Home</a>']
    for t, h in items:
        parts.append('<span class="sep">/</span>')
        parts.append(f'<a href="{h}">{t}</a>' if h else f'<span>{t}</span>')
    return f'<nav class="crumbs" aria-label="Breadcrumb">{"".join(parts)}</nav>'

def phero(h1, cr, sub=None, lead=None, btns="", facts=None, eyebrow=None, img=None, crumb_html=None):
    f = ""
    if facts: f = '<div class="facts">' + "".join(f'<span class="fact">{x}</span>' for x in facts) + "</div>"
    text = f'''{crumb_html or crumbs(cr)}
{f'<span class="eyebrow">{eyebrow}</span>' if eyebrow else ''}<h1 style="margin-top:{'.8rem' if eyebrow else '0'}">{h1}</h1>
{f'<p class="sub">{sub}</p>' if sub else ''}{f'<p class="lead">{lead}</p>' if lead else ''}{f}{f'<div class="btn-row">{btns}</div>' if btns else ''}'''
    if img:
        text = f'''<div class="ph-grid"><div>{text}</div><div class="ph-media"><i class="hud a"></i><i class="hud b"></i>{photo(img, "whole", eager=True)}</div></div>'''
    return f'''<section class="tech-bg page-hero"><span class="glow2"></span><div class="wrap">{text}</div></section>'''

def A(t, h, k="primary", icon=True, **kw):
    attrs = "".join(f' {k2.replace("_", "-")}="{v}"' for k2, v in kw.items())
    if h.startswith("http"): attrs += ' target="_blank" rel="noopener"'
    return f'<a class="btn btn-{k}" href="{h}"{attrs}>{t}{" " + I["arrow"] if icon and k == "primary" else ""}</a>'

def ENQ(t, k="ghost"):
    return f'<a class="btn btn-{k}" href="#enquiry" data-open="enquiry-modal">{t}</a>'

def note(text, warn=False):
    return f'<div class="note{" warn" if warn else ""}">{I["info"]}<span>{text}</span></div>'

def lst(items): return '<ul class="list">' + "".join(f"<li>{x}</li>" for x in items) + "</ul>"

def faq(items): return '<div class="faq">' + "".join(f"<details><summary>{q}</summary><p>{a}</p></details>" for q, a in items) + "</div>"

def section(inner, alt=False, cls="sec"):
    return f'<section class="{cls}{" alt" if alt else ""}"><div class="wrap">{inner}</div></section>'

def head(eyebrow, h2, p=None, center=False):
    return f'<div class="sec-head{" center" if center else ""} reveal"><span class="eyebrow">{eyebrow}</span><h2>{h2}</h2>{f"<p>{p}</p>" if p else ""}</div>'

def btn(label, k):
    """Button from the copy -> working link."""
    l = label.lower()
    to = {"explore programmes": "/courses", "filter courses": "#finder-sec", "view b.tech programmes": "/courses?level=B.Tech", "explore degree programmes": "/courses?inst=Arts+and+Science",
          "explore bba": "/courses/bba", "view diploma programmes": "/courses?level=Polytechnic+Diploma", "explore institutions": "/institutions", "meet the institutions": "/institutions",
          "contact admissions": "/contact", "view documents": "#documents", "explore events": "/news", "explore career support": "#the-three-stage-journey", "pay fees": "#payform"}
    if l in to: return A(label, to[l], k)
    if l.startswith("apply"): return A(label, "/apply", k)
    if "brochure" in l: return f'<a class="btn btn-{k}" href="#" data-toast="The brochure will be available for download soon.">{label}</a>'
    if l.startswith("call"): return A(label, f"tel:{ADMIT_TEL_L}", k, False)
    if l.startswith("whatsapp"): return A(label, WA_L, k, False)
    return ENQ(label, k)

def btns(labels, rest="light"):
    return "".join(btn(b, "primary" if i == 0 else rest) for i, b in enumerate(labels))

def faq_ld(items):
    return {"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
        {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": a}} for q, a in items]}

ORG_LD = {"@context": "https://schema.org", "@type": "EducationalOrganization", "name": "Jai Bharath Group of Educational Institutions",
          "url": "https://www.jaibharathengg.com/", "logo": "https://www.jaibharathengg.com/assets/img/jb-shield.png", "foundingDate": "2002", "telephone": ADMIT_TEL, "email": EMAIL,
          "address": {"@type": "PostalAddress", "streetAddress": "JB Campus, Arackappady, Vengola P.O., Perumbavoor", "addressLocality": "Ernakulam", "addressRegion": "Kerala",
                      "postalCode": "683556", "addressCountry": "IN"}}

# hero photo first, then the photos used down the page
def alternate(h):
    """White and tinted sections take turns."""
    n = [0]
    def f(m): n[0] += 1; return '<section class="sec alt"' if n[0] % 2 == 0 else '<section class="sec"'
    return re.sub(r'<section class="sec(?: alt)?"', f, h)

def expand(path, body, new):
    """First-version page + 2027-28 copy: new hero and quick answer, the existing sections, then the new sections."""
    m = re.match(r'\s*<section class="tech-bg page-hero.*?</section>', body, re.S)
    hero, rest = m.group(0), body[m.end():]
    cr = re.search(r'<nav class="crumbs".*?</nav>', hero, re.S).group(0)
    old_lead = re.search(r'<p class="lead">(.*?)</p>', hero, re.S)
    old_sub = re.search(r'<p class="sub">(.*?)</p>', hero, re.S)
    lead = " ".join(x.group(1) for x in (old_sub, old_lead) if x)
    if path == "academics/all-courses":
        h = re.sub(r"<h1.*?</h1>", f'<h1 style="margin-top:.8rem">{new.h1}</h1><p class="sub">{new.hero}</p>', hero, flags=re.S)
        h = h.replace('<div class="ch-stats">', f'<div class="btn-row">{btns(new.buttons)}</div><div class="ch-stats">')
    else:
        h = phero(new.h1, None, sub=new.hero, lead=lead, btns=btns(new.buttons), img=PM.find(path, PM.HERO), crumb_html=cr)
    QL = {"Apply Now": "/apply", "How to Apply": "/admissions", "All Courses": "/courses", "Scholarships": "/scholarships", "Pay Fees": "/pay-fees", "Hostel and Transport": "/hostel-transport", "Placements": "/placements"}
    label = new.name.split(" (")[0].replace("Jai Bharath ", "")
    if len(label) > 26: label = {"College of Engineering and Technology": "Engineering"}.get(label, label.split(" of ")[-1])
    ctas = f'<div class="btn-row">{A("Apply Now", "/apply")}{ENQ("Talk to Admissions")}</div>'
    alt = 'class="sec alt"' not in rest.split("<section")[-1]
    lead_n = {"about": next(i for i, x in enumerate(new.sections) if x[0].lower().startswith("frequently")) if path == "about" else 0, "placements": 2}.get(path, 0)
    if lead_n:   # the newest copy opens these two pages, the earlier sections follow
        first_alt = 'class="sec alt"' not in rest.split("<section")[1]
        top = C2.bands(new.sections[:lead_n], label, path, first_alt=first_alt)
        out = h + top + rest + C2.bands(new.sections[lead_n:], label, path, start=lead_n + 1, first_alt=alt, faq_btns=ctas)
    elif path.startswith("institutions/"):   # the course boxes sit just before the questions
        k = next(i for i, x in enumerate(new.sections) if x[0].lower().startswith("frequently"))
        out = h + alternate(C2.bands(new.sections[:k], label, path, faq_btns=ctas) + placement_details(path.endswith("management-studies"), path.split("/")[-1]) + rest + C2.bands(new.sections[k:], label, path, start=k + 1, faq_btns=ctas))
    else: out = h + rest + C2.bands(new.sections, label, path, first_alt=alt, faq_btns=ctas)
    if path == "contact":
        line = "Apply Now · How to Apply · All Courses · Scholarships · Pay Fees · Hostel and Transport · Placements"
        assert out.count(line) == 1
        out = out.replace(line, " · ".join(f'<a class="tl" href="{QL[x]}">{x}</a>' for x in line.split(" · ")))
    return out + closing(new.close or "Your future starts here.", [(b, None, None) for b in new.close_btns or new.buttons])

FEE_NOTE = "Admission is subject to eligibility, seat availability and university or board rules."
CAREER_NOTE = "Job roles are examples of pathways and are not a placement guarantee."

# ================================================================== HOME
EMPLOYERS_HOME = ["Schneider Electric", "Tata Consultancy Services", "Infosys", "EY", "HCLTech", "ZF", "Ashok Leyland", "Apollo Tyres", "Tata Electronics", "ClaySys Technologies", "Royal Enfield", "Lenskart", "Reliance Retail", "Talrop", "Aabasoft", "Spider Technosoft", "Neural Networks", "Meeker India Energies", "TATA 1mg Logistics", "Bizpole Business Solutions", "Menzies Aviation"]
# company logos: name -> (file, display name, white artwork that needs a navy tile)
LOGOS = {"SAP": ("sap.svg", 0), "Cisco": ("cisco.svg", 0), "Automation Anywhere": ("automation-anywhere.svg", 0), "Microsoft": ("microsoft.svg", 0), "IBM": ("ibm.svg", 0), "C-APT": ("c-apt.webp", 0),
         "Aabasoft": ("aabasoft.svg", 1), "Tata 1mg Logistics": ("tata-1mg.png", 0), "TATA 1mg Logistics": ("tata-1mg.png", 0), "Bizpole Business Solutions": ("bizpole.png", 0),
         "Spider Technosoft": ("spider-technosoft.webp", 0), "Neural Networks": ("neural-networks.svg", 0), "Meeker India Energies": ("meeker.webp", 0),
         "Schneider Electric": ("schneider-electric.svg", 0), "Tata Consultancy Services": ("tcs.webp", 0), "Infosys": ("infosys.svg", 0), "EY": ("ey.webp", 0), "HCLTech": ("hcltech.webp", 0),
         "ZF": ("zf.svg", 0), "Ashok Leyland": ("ashok-leyland.svg", 0), "Apollo Tyres": ("apollo-tyres.webp", 0), "Tata Electronics": ("tata-electronics.svg", 1), "ClaySys Technologies": ("claysys.webp", 0),
         "Royal Enfield": ("royal-enfield.svg", 0), "Lenskart": ("lenskart.svg", 0), "Reliance Retail": ("reliance-retail.webp", 0), "Aditya Birla Lifestyle Brands": ("aditya-birla-lifestyle.webp", 0),
         "Talrop": ("talrop.webp", 0), "Aabasoft Technologies": ("aabasoft.svg", 1), "TATA 1mg": ("tata-1mg.png", 0),
         "Menzies Aviation": ("menzies.svg", 1), "Menzies Aviation Bangalore": ("menzies.svg", 1)}
PARTNERS = ["SAP", "Cisco", "Automation Anywhere", "Microsoft", "IBM", "C-APT"]
def logo_img(n): return f'<img src="/assets/img/logos/{LOGOS[n][0]}" alt="{esc(n)}" loading="lazy" decoding="async">'
def partner_grid(): return '<ul class="partners reveal" aria-label="Industry and training partners">' + "".join(f"<li>{logo_img(n)}</li>" for n in PARTNERS) + "</ul>"
def partners_section(text, cls="sec", btn=""):
    return f'''
<section class="{cls}" id="our-placement-partners"><div class="wrap">
 <div class="hsplit reveal"><div><span class="eyebrow">Industry and training partners</span><h2>Our Placement Partners</h2></div><div>{text}</div></div>
 {partner_grid()}{btn}
</div></section>'''
def marquee(items):
    chips = "".join(f'<span class="logo-chip{" has-logo" + (" on-navy" if LOGOS[x][1] else "") if x in LOGOS else ""}">{logo_img(x) if x in LOGOS else x}</span>' for x in items)
    return f'<div class="marquee"><div class="marquee-track">{chips}<span class="dup" aria-hidden="true">{chips}</span></div></div>'

INST = [("College of Engineering and Technology", "/institutions/engineering"), ("Arts and Science College", "/institutions/arts-and-science"),
        ("School of Management Studies", "/institutions/management-studies"), ("School of Social Work", "/institutions/social-work"),
        ("Polytechnic College", "/institutions/polytechnic"), ("Institute of Medical Sciences", "/institutions/para-medicals")]
def inst_tiles(page, cls=""): return f'<div class="itiles {cls}">' + "".join(f'<a class="itile" href="{h}">{photo(PM.take(page, p), small=True)}<span><b>{t}</b><i>{I["arrow"]}</i></span></a>' for (t, h), p in zip(INST, PM.TILES[page])) + "</div>"

# one box per course on the home page
def course_boxes():
    rows = [(c["slug"], c["name"], c["level"]) for c in COURSES]
    for after, slug, name in (("bba-ktu", "bba-honours", "BBA (Honours)"), ("bcom", "bcom-honours", "B.Com (Honours)")):
        rows.insert(next(i for i, x in enumerate(rows) if x[0] == after) + 1, (slug, name, "UG"))
    cards = "".join(f'<a class="fcard" href="/courses/{u}" data-i="{i}">{photo(PM.course(u), small=True)}<span><em>{l}</em><b>{esc(n)}</b></span></a>' for i, (u, n, l) in enumerate(rows))
    groups = [("Degree", ("UG",)), ("PG", ("PG",)), ("B.Tech", ("B.Tech",)), ("Diploma", ("Diploma", "Health Diploma"))]
    assert {l for _, _, l in rows} == {l for _, ls in groups for l in ls}, {l for _, _, l in rows}
    index = "".join(f'<div class="ci-row"><b>{g}</b><div>' + "".join(f'<a href="/courses/{u}" data-i="{i}">{esc(n)}</a>' for i, (u, n, l) in enumerate(rows) if l in ls) + "</div></div>" for g, ls in groups)
    return f'''<div class="fan" role="group" aria-label="Courses" tabindex="0">
  <button type="button" class="fan-b prev" aria-label="Previous course">{I["arrow"]}</button><div class="fan-stage">{cards}</div><button type="button" class="fan-b next" aria-label="Next course">{I["arrow"]}</button></div>
 <div class="fan-cta"><a class="btn btn-primary" id="fan-go" href="/courses/{rows[0][0]}">View Course Details {I["arrow"]}</a>{A("View All Courses", "/courses", "ghost")}</div>
 <nav class="cindex reveal" aria-label="All courses by level">{index}</nav>'''

# the four headline figures with the 2027-28 copy that explains them
def impact():
    tk = C2.tokens(dict(map(tuple, SITE[""].sections))["Excellence, Experience and Expertise at Jai Bharath"]); out = ""
    for (_, t, txt), (n, suf) in zip(tk[1:], [(25, ""), (75000, "+"), (400, "+"), (250, "+")]):
        head = f"{n:,}{suf} "; assert t.startswith(head), t
        out += f'''<article class="inum reveal">{photo(PM.find("", t[len(head):]), small=True)}<div class="in-b"><b class="in-n" data-count="{n}" data-suffix="{suf}">{head.strip()}</b><h3>{esc(t[len(head):].rstrip("."))}</h3><p>{txt}</p></div></article>'''
    strip = "".join(f"<li><b>{a}</b><span>{b}</span></li>" for a, b in [("2002", "established"), ("06", "institutions"), ("30", "programmes"), (len(COMBO), "add-on routes")])
    return f'''<div class="hsplit reveal"><div><span class="eyebrow">Excellence, Experience and Expertise</span><h2>Jai Bharath <span class="grad-sky">in numbers</span></h2></div><div><p>{tk[0][1]}</p></div></div>
  <div class="inums">{out}</div><ul class="in-strip reveal">{strip}</ul>'''

NEWS = f'''<section class="sec"><div class="wrap split psplit"><div class="reveal">{photo(PM.find("", "Latest from campus"), "tall")}</div><div class="reveal stack"><span class="eyebrow">News and events</span><h2>Latest from campus</h2>
<div class="card"><span class="tag">Admissions</span><h3 style="margin-top:.7rem">Admissions open for 2027–28.</h3><p>Enquiries are open for degree, postgraduate, B.Tech and diploma programmes.</p>{A("All News", "/news", "ghost")}</div></div></div></section>'''

def home_plus(h):
    """Place the 2027-28 sections between the existing home sections."""
    new = SITE[""]; S = dict(map(tuple, new.sections)); used = []
    parts = re.split(r"(?=\n<section)", h)
    parts = [x for x in parts if x.strip()]
    def take(*names):
        out = []
        for n in names:
            k = next(x for x in S if x.startswith(n)); used.append(k); out.append((k, S[k]))
        return out
    n = [1]
    def B(*names, alt=False):
        r = C2.bands(take(*names), "Jai Bharath", "", start=n[0], first_alt=alt, faq_btns=f'<div class="btn-row">{A("Apply Now", "/apply")}{ENQ("Talk to Admissions")}</div>')
        n[0] += len(names); return r
    # the partner paragraph moves out of the placements copy and sits with the logos
    pl = next(x for x in S if x.startswith("Placements and")); at = next(i for i, b in enumerate(S[pl]) if b["k"] == "p" and C2.plain(b["runs"]) == "Our Placement Partners")
    partners = partners_section(C2.render([S[pl][at + 1]]), "sec alt"); S[pl] = S[pl][:at] + S[pl][at + 2:]
    # parts: 0 hero 1 about 2 programmes 3 impact 4 expertise 5 why 6 placements 7 alumni 8 cards 9 news+faq; left out on request: innovation, internships
    used += [next(x for x in S if x.startswith(k)) for k in ("Excellence", "Innovation")]     # told inside the figures section / left out
    out = [parts[0], B("Welcome"), parts[1], parts[2], B("Why Students", "Our Six"), B("Programmes After"),
           parts[3], B("Areas of", "Departments"), parts[5], partners, parts[6], B("Placements and"),
           B("How We Teach", "Campus Facilities", "Student Life", "Community and", "Meet Our", "Leadership"), parts[7], parts[8], B("How to Apply"), NEWS,
           B("Frequently")]
    # the first version's five questions join the new answers to the same questions
    old = dict(re.findall(r"<details><summary>(.*?)</summary><p>(.*?)</p></details>", "".join(parts[9:]), re.S))
    same = {"Which colleges are part": "Which colleges are part of the group?", "Where is the campus": "Where is Jai Bharath located?", "Which courses are available after Plus": "Which courses can I join after Plus Two?",
            "Which courses are available after Class": "Which courses can I join after Class 10?", "How do I apply": "How do I apply?"}
    assert len(old) == 5, old.keys()
    for q, a in old.items():
        t = f"<summary>{next(v for k, v in same.items() if q.startswith(k))}</summary><p>"
        assert out[-1].count(t) == 1, t
        out[-1] = out[-1].replace(t, t + a + " ")
    step = S["Your Next Step"]; used.append("Your Next Step")
    out.append(closing("Your next chapter starts here.", [(b, None, None) for b in new.close_btns], C2.fmt(step[0]["runs"])))
    assert set(used) == set(S), set(S) - set(used)
    return alternate("".join(out))

home = f'''
<section class="tech-bg hero has-photo"><picture class="hero-bg"><source media="(max-width:760px)" srcset="/assets/img/photos/hero-gate-md.webp"><img src="/assets/img/photos/hero-gate-md.webp" srcset="/assets/img/photos/hero-gate-md.webp 1280w, /assets/img/photos/hero-gate.webp 2400w" sizes="100vw" alt="The Jai Bharath main entrance gate with the college building behind it" width="1920" height="1280" fetchpriority="high" decoding="async"></picture><div class="wrap">
 <div class="reveal">
  <span class="chip-live"><i></i>Admissions Open 2027–28</span>
  <h1>Jai Bharath Group of <span class="line2">Educational Institutions</span></h1>
  <p class="tagline">Rise Beyond Limits.</p><p class="heroline">{SITE[""].hero}</p>
  <p class="lead">Study degree, postgraduate, engineering and polytechnic programmes at Jai Bharath Group of Educational Institutions, Ernakulam.</p>
  <div class="btn-row">{btns(SITE[""].buttons)}</div>
  <div class="code-strip"><span class="c">// est. 2002 · Ernakulam, Kerala</span><br><span class="k">const</span> future = jb.<span class="k">enrol</span>(<span class="s">"2027–28"</span>);<span class="cursor"></span></div>
  <div class="hero-stats"><div><b data-count="25" data-suffix="">25</b><span>Years</span></div><div><b data-count="75000" data-suffix="+">75,000+</b><span>Alumni</span></div><div><b data-count="30" data-suffix="">30</b><span>Courses</span></div></div>
 </div>
 <div class="glass reveal" id="hero-enquiry"><h3>Admission Enquiry</h3><p>Tell us your course interest and our admissions team will call you.</p>{enquiry_form("Send Enquiry", "Course", compact=True)}</div>
</div></section>

<section class="sec"><div class="wrap split">
 <div class="reveal"><span class="eyebrow">About Jai Bharath</span><h2 style="margin:.8rem 0 1.1rem">25 Years of <span class="grad-text">Academic Excellence</span></h2>
  <p style="margin-bottom:1rem">Jai Bharath Group of Educational Institutions celebrates 25 Years of Academic Excellence. Established in 2002 and managed by Jai Bharath Educational Foundation, Kochi, it offers programmes in engineering, computer applications, arts and science, management and para medical education. Education here goes beyond the classroom.</p>
  <p>Our institutions: Jai Bharath College of Engineering and Technology, Arts and Science College, School of Management Studies, School of Social Work, Polytechnic College and Institute of Medical Sciences.</p>
  <div class="btn-row">{A("Read About Us", "/about")}</div></div>
  <div class="reveal">{inst_tiles("")}</div>
</div></section>

<section class="sec alt" id="programmes"><div class="wrap">
 <div class="fan-head reveal"><span class="eyebrow">Programmes</span><h2>Degree, PG, B.Tech and diploma courses</h2><p>Choose a course to see its subjects, eligibility and careers.</p></div>
 {course_boxes()}
</div></section>

<section class="sec tech-bg"><span class="glow2"></span><div class="wrap">
  {impact()}
</div></section>

<section class="sec"><div class="wrap">
 {head("Expertise", "Our areas of expertise")}
 <div class="grid g4">
  {"".join(f'<div class="card reveal"><span class="idx">0{i+1}</span><div class="ico">{I[ic]}</div><h3>{t}</h3><p>{d}</p></div>' for i, (t, d, ic) in enumerate([
    ("Computing and cyber", "applications, computer science and digital forensics.", "shield"),
    ("Commerce and management", "accounting, business and leadership.", "chart"),
    ("Engineering and technology", "degree and diploma routes.", "cpu"),
    ("Social sciences", "social work and psychology.", "users")]))}
 </div>
 <div class="mt-3 reveal"><span class="eyebrow">Departments and programme areas</span><div class="pills mt-1">
  {"".join(f'<span class="pill">{x}</span>' for x in ["Computer Applications", "Computer Science", "Cyber Forensics", "Commerce", "Management", "Social Work", "Psychology", "Engineering", "Polytechnic", "Health Inspector"])}
 </div></div>
</div></section>

<section class="sec alt"><div class="wrap">
 {head("Why Jai Bharath", "Why choose Jai Bharath")}
 <div class="grid g4">
  {"".join(f'<div class="card reveal"><div class="ico">{I[ic]}</div><h3>{t}</h3><p>{d}</p></div>' for t, d, ic in [
    ("360° placement support", "e-resume, job fitment analysis, AI internship finder and AI job portal.", "route"),
    ("Industry certifications", "programmes linked to SAP, Cisco, Automation Anywhere, Microsoft, IBM and C-APT.", "badge"),
    ("Career mentors", "more than 250 mentors to guide career choices.", "users"),
    ("Many routes, one group", "diploma, degree and postgraduate options.", "spark")])}
 </div>
</div></section>

<section class="sec"><div class="wrap">
 {head("College placements", "Our Career Readiness Journey has three stages.")}
 <div class="journey reveal">
  <div class="step"><div class="num">01</div><h3>Foundation</h3><p>skills, communication and aptitude.</p></div>
  <div class="step"><div class="num">02</div><h3>Growth</h3><p>industry exposure, certifications and mentoring.</p></div>
  <div class="step"><div class="num">03</div><h3>Launch</h3><p>placement orientation, recruiter interaction and campus drives.</p></div>
 </div>
 <p class="mt-3 reveal"><b style="color:var(--ink)">Employers of our featured students:</b> {", ".join(EMPLOYERS_HOME[:-1])} and {EMPLOYERS_HOME[-1]}.</p>
 <div class="mt-1 reveal">{marquee(EMPLOYERS_HOME)}</div>
 <div class="btn-row">{A("See Placements", "/placements")}</div>
</div></section>

<section class="sec"><div class="wrap">
 {head("Alumni", "What our alumni say")}
 <div class="grid g4">
  {"".join(f'<div class="reveal"><div class="quote"><div class="mark">“</div><blockquote>{q}</blockquote><div class="who"><span class="av">{n[0]}</span><div><b>{n}</b><span>{c}</span></div></div></div></div>' for q, n, c in [
    ("JBASC gave me the confidence and skills I needed to grow both academically and personally.", "Nivedhya T B", "Aabasoft"),
    ("Studying at Jai Bharath Arts &amp; Science College was one of the best decisions I made.", "Rinsha Sherin P", "CAFS"),
    ("I had an amazing experience at JBASC with great teachers and excellent facilities.", "Vidhun Vincent", "TATA 1mg Logistics"),
    ("The college provided a perfect balance of academics and extracurricular activities.", "Anju R", "Menzies Aviation")])}
 </div>
</div></section>

<section class="sec alt"><div class="wrap"><div class="grid g3">
 <div class="card pic-card reveal">{photo(PM.find("", "Student achievements"), small=True)}<div class="pc"><h3>Student achievements</h3><p>Every result, medal and stage performance starts with practice. We celebrate our students in academics, sports, arts and community service.</p><a class="link-arrow" href="/campus-life">See Achievements {I["arrow"]}</a></div></div>
 <div class="card pic-card reveal">{photo(PM.find("", "Campus gallery"), small=True)}<div class="pc"><h3>Campus gallery</h3><p>See classrooms, labs, library, celebrations and sports at Jai Bharath.</p><a class="link-arrow" href="/gallery">View Gallery {I["arrow"]}</a></div></div>
 <div class="card pic-card reveal">{photo(PM.find("", "Clubs and campus life"), small=True)}<div class="pc"><h3>Clubs and campus life</h3><p>College life goes beyond the timetable. Arts, sports, technical fests and community service give students room to lead, create and make friends.</p><a class="link-arrow" href="/campus-life">See Campus Life {I["arrow"]}</a></div></div>
</div></div></section>

<section class="sec"><div class="wrap split top">
 <div class="reveal"><span class="eyebrow">News and events</span><h2 style="margin:.8rem 0 1.2rem">Latest from campus</h2>
  <article class="card"><span class="tag">Admissions</span><h3 style="margin-top:.8rem">Admissions open for 2027–28.</h3><p>Enquiries are open for degree, postgraduate, B.Tech and diploma programmes.</p><a class="link-arrow" href="/news">All News {I["arrow"]}</a></article></div>
 <div class="reveal"><span class="eyebrow">FAQ</span><h2 style="margin:.8rem 0 1.2rem">Frequently asked questions</h2>
  {faq([("Which colleges are part of Jai Bharath?", "Management and engineering technology, arts and science, management studies, social work, polytechnic and medical sciences."),
        ("Where is the campus?", "JB Campus, Arackappady, Vengola P.O., Perumbavoor, Ernakulam, Kerala 683556."),
        ("Which courses are available after Plus Two?", "BBA, BCA, B.Com, B.Sc, BSW, B.Tech and the Health Inspector diploma, subject to eligibility."),
        ("Which courses are available after Class 10?", "Three-year polytechnic diploma programmes."),
        ("How do I apply?", f'Use <a href="/apply" style="color:var(--navy);font-weight:600">Apply Now</a>, or call <a href="tel:{ADMIT_TEL_L}" style="color:var(--navy);font-weight:600">{ADMIT_TEL}</a>.')])}</div>
</div></section>
<!--end-->'''
home = home_plus(home)
page("", "Colleges | Jai Bharath Admissions 2027–28",
     "Jai Bharath colleges in Ernakulam: degree, MBA, MSW, B.Tech and polytechnic diploma courses. Send your admission enquiry online.",
     home, ld=[ORG_LD], kw="colleges in Perumbavoor, degree colleges in Perumbavoor, engineering college in Perumbavoor, polytechnic college in Ernakulam, MBA college in Ernakulam, BCA college in Ernakulam")

# ================================================================== ABOUT
about = phero("About Jai Bharath", [("About", None)], sub="Rise Beyond Limits.", eyebrow="Who we are") + f'''
<section class="sec"><div class="wrap split top">
 <div class="prose reveal">
  <h2 style="margin-top:0">Who we are</h2>
  <p>Jai Bharath Group of Colleges was established in 2002 and is managed by Jai Bharath Educational Foundation, Kochi. It marks 25 Years of Academic Excellence, with more than 75,000 alumni. The institutions are associated with AICTE New Delhi, DTE Kerala, Mahatma Gandhi University, APJ Abdul Kalam Technological University and DHS, as applicable to each programme.</p>
  <h2>Our belief</h2>
  <p>Education should go beyond textbooks and examinations. A student should leave with knowledge, a usable skill, confidence and a sense of responsibility.</p>
 </div>
 <div class="grid reveal">
  <div class="card"><span class="tag">Vision</span><p class="mt-1" style="color:var(--text)">To achieve excellence in technical education through professional ethics and personality development, while creating an inspiring environment that encourages freedom, empowerment, creativity and innovation.</p></div>
  <div class="card"><span class="tag">Mission</span><p class="mt-1" style="color:var(--text)">To develop global leaders and socially responsible citizens through a balanced approach that brings together traditional values, modern technology, research and professional competence.</p></div>
 </div>
</div></section>
<section class="sec tech-bg"><span class="glow2"></span><div class="wrap">
 {head("Core values", "What we stand for", center=True)}
 <div class="grid g3">{"".join(f'<div class="card-dark reveal"><div class="ico">{I[ic]}</div><h3>{v}</h3></div>' for v, ic in [("Integrity", "shield"), ("Excellence", "badge"), ("Inclusion", "users"), ("Discipline", "gear"), ("Compassion", "heart"), ("Innovation", "spark")])}</div>
</div></section>
<section class="sec"><div class="wrap split top">
 <div class="prose reveal"><h2 style="margin-top:0">Our approach</h2><p>Classroom learning, practical sessions, projects, internships and field work, together with communication and personality development.</p>
  <h2>Our history</h2><p>Jai Bharath Group was founded in 2002 and has grown into an academic community offering undergraduate, postgraduate, diploma and professional programmes.</p></div>
 <div class="card reveal" style="background:var(--grad-soft)"><span class="tag">Chairman</span><h3 style="margin-top:1rem;font-size:1.5rem">Er. A. M. Kharim</h3><p class="mono" style="font-size:.85rem">B.Sc. (Engg), MIE</p><p class="mt-1" style="color:var(--text)">The governing body is committed to supporting each learner's goals through quality education.</p><a class="link-arrow" href="/about/messages">Leadership Messages {I["arrow"]}</a></div>
</div></section>
<section class="sec alt"><div class="wrap">
 {head("Our institutions", "Six places to learn")}
 <div class="grid g3">{"".join(f'''<a class="inst-tile reveal" href="{h}">
   <div class="it-top"><span class="it-ico">{I[ic]}</span><span class="it-num">0{n+1}</span></div>
   <span class="it-k">{k}</span><h3>{t}</h3>
   <div class="it-pills">{"".join(f'<span>{x}</span>' for x in d)}</div>
   <span class="it-go">Explore <i>{I["arrow"]}</i></span></a>''' for n, (t, k, d, h, ic) in enumerate([
   ("College of Engineering and Technology", "AICTE · KTU", ["B.Tech", "BCA", "MCA", "BBA", "MBA"], "/institutions/engineering", "cpu"),
   ("Arts and Science College", "MG University", ["B.Com", "BCA", "MCA", "Science programmes"], "/institutions/arts-and-science", "book"),
   ("School of Management Studies", "Management", ["MBA"], "/institutions/management-studies", "chart"),
   ("School of Social Work", "Social Work", ["BSW", "MSW"], "/institutions/social-work", "users"),
   ("Polytechnic College", "After Class 10", ["Computer", "Mechanical", "Civil", "Electrical and Electronics", "Automobile", "Cyber Forensics and Information Security"], "/institutions/polytechnic", "gear"),
   ("Institute of Medical Sciences", "Public health", ["Diploma in Health Inspector"], "/institutions/para-medicals", "heart")]))}</div>
 <div class="btn-row">{A("Explore Courses", "/courses")}{A("Visit Our Campus", "/facilities", "ghost")}</div>
</div></section>'''
page("about", "About Jai Bharath | Educational Group",
     "The story, vision, mission and values of Jai Bharath Group of Educational Institutions.", about,
     kw="about Jai Bharath, educational institutions Perumbavoor")

msgs = phero("Messages from our leadership", [("About", "/about"), ("Leadership Messages", None)]) + f'''
<section class="sec"><div class="wrap"><div class="grid g2">
 <div class="card reveal" style="padding:40px"><span class="tag">From the Management</span><div class="quote" style="border:0;padding:0;margin-top:1rem"><div class="mark">“</div>
  <blockquote>Dear students and parents, choosing a college is choosing a direction. Our aim has always been to bring meaningful education within reach and to help young people discover what they can do. We invite you to learn with us, ask questions, try new things and rise beyond limits.</blockquote></div></div>
 <div class="card reveal" style="padding:40px"><span class="tag">From the Academic Leadership</span><div class="quote" style="border:0;padding:0;margin-top:1rem"><div class="mark">“</div>
  <blockquote>A good campus teaches more than a syllabus. It teaches how to think, how to work with others and how to keep learning. Our teachers are here to guide you, and we expect you to bring your effort and curiosity. Together we can turn potential into achievement.</blockquote></div></div>
</div></div></section>'''
page("about/messages", "Message from the Management | Jai Bharath",
     "A message to students and parents from the management and academic leadership of Jai Bharath.", msgs, active="/about/messages")

# ================================================================== COURSES (finder)
FILTERS = [("qual", "Your qualification", ["After Class 10", "After Plus Two", "After a degree", "Working professional"]),
           ("level", "Level", ["Undergraduate", "Postgraduate", "B.Tech", "Polytechnic Diploma", "Health Diploma"]),
           ("area", "Area of interest", ["Engineering", "Computing and Cyber", "Management", "Commerce", "Science", "Social Work", "Health"]),
           ("inst", "Institution", ["Engineering and Technology", "Arts and Science", "Management Studies", "Social Work", "Polytechnic", "Medical Sciences"]),
           ("uni", "University or board", ["MG University", "KTU", "DTE Kerala"]),
           ("dur", "Duration", ["2 years", "3 years", "4 years"]),
           ("addon", "Professional add-on", ["With add-on", "Without add-on"])]
CHEV_S = '<svg viewBox="0 0 12 12" fill="none" stroke="currentColor" stroke-width="1.8"><path d="m3 4.5 3 3 3-3"/></svg>'
SHORT = {"qual": "Qualification", "level": "Level", "area": "Area", "inst": "Institution", "uni": "University", "dur": "Duration", "addon": "Add-on"}
filters_html = "".join(
    f'<div class="fpill" data-f="{n}"><button type="button" class="fp-btn" aria-haspopup="true">{SHORT[n]}<b class="fp-n"></b>{CHEV_S}</button>'
    f'<div class="fp-pop"><div class="fp-head"><span>{t}</span><button type="button" class="fp-clear">Clear</button></div>'
    + "".join(f'<label><input type="checkbox" name="{n}" value="{esc(o)}"><span>{o}</span><em>{sum(1 for c in COURSES if o in c["f"][n])}</em></label>' for o in opts)
    + "</div></div>" for n, t, opts in FILTERS)

PATHS = [("After Class 10", "10", "Polytechnic diplomas in Computer, Mechanical, Civil, Cyber Forensic and Information Security, Electrical and Electronics, and Automobile Engineering, with lateral entry to the second year for eligible students.", "gear"),
         ("After Plus Two", "+2", "BBA (MG), BBA (KTU), BCA (MG), BCA (KTU), B.Com, B.Sc Computer Science, B.Sc Cyber Forensics, B.Sc Psychology, BSW, B.Tech (eight branches) and Diploma in Health Inspector.", "cpu"),
         ("After a degree", "UG", "MBA Dual Specialization, MBA (KTU), MBA Shipping and Logistics Management, MCA, MSW.", "badge")]
def _path(i, t, k, d, ic):
    n = sum(1 for c in COURSES if t in c["f"]["qual"])
    return (f'<button type="button" class="path reveal" data-qual="{t}">'
            f'<span class="path-top"><span class="path-ico">{I[ic]}</span><span class="path-node mono">{k}</span></span>'
            f'<span class="path-k mono">pathway_0{i+1}</span><h3>{t}</h3><p>{d}</p>'
            f'<span class="path-go"><b class="mono">{n} programmes</b><span>Show courses {I["arrow"]}</span></span></button>')
paths_html = "".join(_path(i, *p) for i, p in enumerate(PATHS))

# programmes that are new in the 2027-28 copy also join the finder
def add_course(slug, after, base, name, duration, dur, entry):
    b = BY[base]; n = COURSE[slug]
    f = {k: list(v) for k, v in b["f"].items()}; f.update(dur=[f"{dur} years"], addon=["With add-on"], uni=[])
    c = dict(slug=slug, group="UG", name=name, title=n.title, meta=n.meta, kw=n.kw, answer=C2.plain(n.quick[0]["runs"]), h1=n.h1, level=b["level"], duration=duration, entry=entry,
             inst=b["inst"], durN=dur, f=f, facts=[], fees="", faqs=[], related=None, buttons=["Apply Now", "Talk to Admissions"], new_only=True)
    BY[slug] = c; COURSES.insert(COURSES.index(BY[after]) + 1, c)
add_course("bba-honours", "bba-ktu", "bba-mg-university", "BBA (Honours)", "4 years", 4, "Plus Two")
add_course("bcom-honours", "bcom", "bcom", "B.Com (Honours)", "4 years", 4, "Plus Two")

hero_stats = "".join(f'<div><b class="mono">{a}</b><span>{b}</span></div>' for a, b in [
    (f"{len(COURSES)}", "programmes"), (f"{len(COMBO)}", "add-on routes"), ("06", "institutions"), ("MG · KTU · DTE", "university / board")])

TERMINAL = '''<div class="terminal reveal" aria-hidden="true"><div class="t-bar"><i></i><i></i><i></i><span>jb-courses — query</span></div>
<pre><span class="c"># one place to search, filter and compare every course</span>
<span class="k">$</span> jb courses <span class="s">--after</span> plus-two <span class="s">--area</span> computing
<span class="o">✓</span> BCA (MG)               6 semesters
<span class="o">✓</span> BCA (KTU)              as per KTU
<span class="o">✓</span> B.Sc Computer Science  6 semesters
<span class="o">✓</span> B.Sc Cyber Forensics   6 semesters
<span class="o">✓</span> B.Tech AI and ML       4 years
<span class="k">$</span> <span class="cursor"></span></pre></div>'''

GROUP_ICO = {"bba": "chart", "bcom": "card", "bca": "cpu", "bsc": "spark", "sw": "users", "cse": "cpu", "civil": "building", "mech": "gear", "eee": "spark", "ece": "route",
             "dcomp": "cpu", "dmech": "gear", "dciv": "building", "dwp": "users", "deee": "spark", "dauto": "bus"}
def combo_card(u, title=None):
    n = COURSE[u]
    return (f'<a class="xcard" href="/courses/{u}" data-g="{COMBO[u][0]}" data-s="{esc((n.name + " " + n.kw).lower())}">{photo(PM.course(u), small=True)}'
            f'<span class="xb"><span class="lv">{COMBO[u][1]}</span><b>{esc(title or n.name)}</b><span class="xgo">View programme {I["arrow"]}</span></span></a>')
def explorer():
    tabs = "".join(f'<button type="button" class="tab{" on" if i == 0 else ""}" data-g="{g[0]}">{g[1]}<em>{sum(1 for u in COMBO if COMBO[u][0] == g[0])}</em></button>' for i, g in enumerate(GROUPS))
    return f'''<section class="sec alt" id="addons"><div class="wrap" id="explore">
 <div class="hsplit"><div><span class="eyebrow">Add-on programmes</span><h2>{len(COMBO)} degree and diploma routes with an add-on</h2></div>
 <div><p>Pick your main course, then open the add-on that fits your goal.</p><div class="searchbar xsearch">{I["search"]}<input id="xq" type="text" autocomplete="off" placeholder="Search add-ons: CNC, cloud, aviation, CMA" aria-label="Search add-on programmes"></div></div></div>
 <div class="tabs xtabs">{tabs}</div>
 <div class="xgrid">{"".join(combo_card(u, C2.addon_name(u)) for u in COMBO)}</div>
 <p class="xempty" hidden>No add-on matches this search. Try another word or talk to our admissions team.</p>
</div></section>'''

courses_page = f'''<section class="tech-bg page-hero ch-hero"><span class="glow2"></span><div class="wrap ch-grid">
 <div>{crumbs([("Courses", None)])}<span class="eyebrow">Course finder</span><h1 style="margin-top:.8rem">All Courses at Jai Bharath</h1>
 <p class="lead">Find the programme that matches your qualification and interest.</p>
 <div class="ch-stats">{hero_stats}</div></div>
 {TERMINAL}
</div></section>
<section class="sec-sm"><div class="wrap"><div class="paths">{paths_html}</div></div></section>
<section class="finder-sec" id="finder-sec"><div class="wrap" id="finder">
 <div class="ftool">
  <div class="ftool-row">
   <div class="searchbar">{I["search"]}<input id="q" type="text" autocomplete="off" placeholder="Search by course name or career interest" aria-label="Search courses"></div>
   <div class="view-switch"><button type="button" class="on" data-view="grid">Cards</button><button type="button" data-view="table">Table</button></div>
   <div class="sortbox"><select id="sort" aria-label="Sort by"><option value="">Sort by</option><option value="name">Course name</option><option value="duration">Duration</option></select></div>
  </div>
  <div class="fpills">{filters_html}<button class="fp-reset" type="button" data-clear-all>Clear All</button></div>
 </div>
 <div class="fstatus"><span class="count mono" id="count">{len(COURSES)} courses found</span><div class="chips" id="chips"></div></div>
 <div class="ccards" id="ccards"></div>
 <div class="table-wrap" id="ctable" style="display:none"><table class="data"><thead><tr><th>Course</th><th>Level</th><th>Duration</th><th>Entry</th><th>Institution</th></tr></thead><tbody></tbody></table></div>
 <div class="empty" id="empty"><div class="empty-ico">{I["search"]}</div><h3>No course matches these filters.</h3><p class="mt-1">Clear a filter or talk to our admissions team.</p><div class="btn-row" style="justify-content:center"><button class="btn btn-ghost" type="button" data-clear-all>Clear All</button>{ENQ("Talk to Admissions", "primary")}</div></div>
 <div class="help-band"><div class="hb-ico">{I["users"]}</div><div><h3>Not sure which course fits you?</h3><p>Request a free call back from our admissions team.</p></div>{ENQ("Request a Call Back", "primary")}</div>
</div></section>
{explorer()}
<div class="compare-bar" id="compare-bar"><span>0 of 3 selected</span><button class="btn btn-ghost btn-sm" id="clear-compare" type="button">Clear</button><button class="btn btn-primary btn-sm" id="do-compare" type="button">Compare</button></div>
<div class="modal" id="compare-modal"><div class="modal-box wide"><button class="modal-close" aria-label="Close">×</button><h3>Compare courses</h3><p>Up to three courses side by side.</p><div id="compare-out"></div></div></div>
'''
page("courses", "Courses After 10th, Plus Two and Degree | Jai Bharath",
     "Compare UG, PG, B.Tech and diploma courses at Jai Bharath, with duration, eligibility and add-ons.", courses_page,
     kw="courses after plus two Kerala, courses after degree, diploma after 10th", canonical="/courses", active="/courses", head_extra="FINDER")

# ================================================================== COURSE PAGES
def course_btn(label):
    l = label.lower()
    if l.startswith("apply"): return A(label, "/apply")
    if l == "pay application fee": return A(label, "/pay-fees", "ghost")
    if "brochure" in l: return f'<a class="btn btn-ghost" href="#" data-toast="The brochure will be available for download soon.">{label}</a>'
    if l == "choose add-on": return A(label, "#add-on-combinations", "ghost")
    return ENQ(label)

GROUP_CRUMB = {"UG": "Undergraduate", "PG": "Postgraduate", "BTECH": "B.Tech", "DIP": "Polytechnic Diploma", "HEALTH": "Health Diploma"}

ELIG_DEG = "Plus Two"
def glance(new):
    rows = next(b for h, b in new.sections if h == "Course at a glance")[0]["rows"]
    return [(C2.plain_cell(a), C2.plain_cell(b)) for a, b in rows]
def row(new, *keys):
    for a, b in glance(new):
        if any(k in a.lower() for k in keys): return b
    return None

def old_blocks(c):
    """Sections written for the first version of the site: syllabus and careers."""
    ov = ""
    if c.get("answer") and c["slug"] in COURSE: ov += f'<p>{c["answer"]}</p>'
    if c.get("overview"): ov += f'<p>{c["overview"]}</p>'
    if c.get("eligibility"): ov += f'<div class="callout"><h3>Eligibility</h3><p>{c["eligibility"]}</p></div>'
    if c.get("specialisations") and c["group"] == "UG": ov += f'<h3 class="subh">Specialisations</h3>{lst(c["specialisations"])}'
    if c.get("syllabus"): ov += '<h3 class="subh">Syllabus</h3><div class="sem-grid">' + "".join(f'<div class="sem"><div class="t">{a}</div><p>{b}</p></div>' for a, b in c["syllabus"]) + "</div>"
    if c.get("syllabus_text"): ov += f'<h3 class="subh">Syllabus</h3><p>{c["syllabus_text"]}</p>'
    if c.get("study"): ov += f'<h3 class="subh">{c.get("study_label", "What you study")}</h3><p>{c["study"][0].upper() + c["study"][1:]}</p>'
    if c.get("electives"): ov += '<h3 class="subh">Electives</h3><div class="sem-grid">' + "".join(f'<div class="sem"><div class="t">{a}</div><p>{b}</p></div>' for a, b in c["electives"]) + "</div>"
    if c.get("specialisations") and c["group"] != "UG": ov += '<h3 class="subh">Specialisations</h3><div class="pills">' + "".join(f'<span class="pill">{x}</span>' for x in c["specialisations"]) + "</div>"
    if c.get("addons"):
        ov += '<h3 class="subh">Add-ons</h3><div class="grid">' + "".join(
            f'<div class="addon"><span class="h">{a[1]}</span><div><b>{a[0]}</b>{f"<p>{a[2]}</p>" if len(a) > 2 else ""}</div></div>' for a in c["addons"]) + "</div>"
        if c.get("addon_note"): ov += note(c["addon_note"])
    if c.get("addons_list"): ov += f'<h3 class="subh">Add-on{"s" if len(c["addons_list"]) > 1 else ""}</h3><div class="pills">' + "".join(f'<span class="pill">{x}</span>' for x in c["addons_list"]) + "</div>"
    trio = ""
    if c.get("why"): trio += f'<div class="card"><h3>Why choose it</h3><p>{c["why"][0].upper() + c["why"][1:]}</p></div>'
    if c.get("careers"): trio += f'<div class="card"><h3>Careers</h3><p>{c["careers"][0].upper() + c["careers"][1:]}</p></div>'
    if c.get("higher"): trio += f'<div class="card"><h3>{c.get("higher_label", "Higher study")}</h3><p>{c["higher"][0].upper() + c["higher"][1:]}</p></div>'
    return (ov, f'<div class="trio">{trio}</div>{note(CAREER_NOTE)}' if trio else "")

APPLY_BLOCK = '''<ol class="apply-steps two"><li>Choose your course.</li><li>Fill the online application.</li><li>Upload your documents.</li><li>Pay the ₹1,000 application fee.</li><li>Attend document verification and join.</li></ol>
<div class="callout"><h3>Documents</h3><p>SSLC certificate, qualifying examination mark lists, transfer certificate, conduct certificate, identity proof, passport size photographs and category certificates where applicable.</p></div>'''

APP_FEE_BLOCK = f'''<div class="appfee"><div class="af-l"><span class="mono">Application fee</span><b>{APP_FEE}</b></div>
<div class="af-r"><p>Pay the application fee online when you submit your application. If you have a coupon code, enter it on the payment page.</p><div class="btn-row">{A("Apply Now", "/apply")}{A("Pay Application Fee", "/pay-fees", "ghost")}</div></div></div>'''

# extra links from a programme page to its university pathways
PATHWAYS = {"bba": ["bba-mg-university", "bba-ktu", "bba-honours"], "mba": ["mba-mg-university", "mba-ktu", "mba-shipping-logistics"], "bca": ["bca-ktu", "mca"], "bcom": ["bcom-honours"],
            "bba-honours": ["bba-mg-university", "bba-ktu"], "bcom-honours": ["bcom"],
            "bba-mg-university": ["bba-ktu", "bba-honours"], "bba-ktu": ["bba-mg-university", "bba-honours"], "bca-ktu": ["bca", "mca"],
            "mba-mg-university": ["mba-ktu", "mba-shipping-logistics"], "mba-ktu": ["mba-mg-university", "mba-shipping-logistics"], "mba-shipping-logistics": ["mba-mg-university", "mba-ktu"]}
# the 2027-28 copy describes these university pathways on one shared page
PARENT = {"bba-mg-university": "bba", "bba-ktu": "bba", "bca-ktu": "bca", "mba-mg-university": "mba", "mba-ktu": "mba", "mba-shipping-logistics": "mba"}
def shared_copy(slug):
    """2027-28 copy for a course without a page of its own: the shared degree page, or the institute page for Health Inspector."""
    c = BY[slug]
    if slug in PARENT: n = copy.copy(COURSE[PARENT[slug]]); n.hero = c["sub"] or n.hero
    elif slug == "diploma-health-inspector":
        n = copy.copy(C2.SITE["institutions/para-medicals"]); n.hero = c["sub"]; n.buttons = ["Apply Now", "Download Brochure", "Talk to Admissions"]
        n.sections = [s for s in n.sections if s[0] not in ("Programme Details", "Campus and student life", "Admission 2027-28")]
        n.close = "Protect health. Build a purposeful career."
    else: return None
    n.h1, n.title, n.meta, n.kw = c["h1"], c["title"], c["meta"], c["kw"]
    return n
def pathway_cards(slugs):
    out = ""
    for s_ in slugs:
        c = BY[s_]
        out += f'<a class="xcard" href="/courses/{c["slug"]}">{photo(PM.course(c["slug"]), small=True)}<span class="xb"><span class="lv">{c["duration"]}</span><b>{c["name"]}</b><span class="xgo">View programme {I["arrow"]}</span></span></a>'
    return f'<div class="xgrid in">{out}</div>'

COPY_ORDER = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), "order.json"), encoding="utf-8"))
def in_copy_order(slug, body):
    """The newest 2027-28 copy leads, in its own order; sections kept from earlier copy sit before eligibility and placement support."""
    order = {}
    for i, h in enumerate(COPY_ORDER.get(slug, [])): order.setdefault(C2.norm(h), i)
    if not order: return body
    def at(*names): return next((order[n] for n in names if n in order), None)
    tail = min([x for x in (at("eligibility"), at("placement support")) if x is not None], default=99)
    def rank(h):
        t = C2.norm(h)
        if t == "course at a glance": return -1
        if t in order: return order[t]
        if t == "future scope" and at("industry demand and future scope") is not None: return at("industry demand and future scope") + .1
        if re.match(r"(eligib|who can apply|entry|admission req)", t): return tail
        if "add on" in t and at("add on programmes", "add on programme") is not None: return at("add on programmes", "add on programme")
        return tail - .5
    return sorted(body, key=lambda x: rank(x[0]))

EMP = EMPLOYERS_HOME[:13] + ["Aditya Birla Lifestyle Brands"] + EMPLOYERS_HOME[13:]
EMP_ALSO = ["Expertise (Riyadh, Saudi Arabia)", "Saranpric", "Belight Enterprises", "Fortune Morris Garages", "AI Data Creation", "Alturist", "Ishkan Aviation", "Vandhe Bharath Express", "CAFS"]
TOP = [("Reliance Retail", "reliance-retail", [("Sreehari Sabu", "sreehari-sabu"), ("Alith Kumar D", "alith-kumar"), ("Mohammed Faris K.C", "mohammed-faris"), ("Nithin Krishna P.A", "nithin-krishna"), ("Hrithik K.V", "hrithik")]),
       ("Tata Consultancy Services", "tcs", [("Sneha P.R", "sneha"), ("Anusree P.A", "anusree"), ("Sandra Nelson", "sandra-nelson")]),
       ("EY", "ey", [("Vinayak", "vinayak"), ("Tiya Thomas Mani", "tiya-thomas-mani"), ("Sreelekshmi K.U", "sreelekshmi")]),
       ("HCLTech", "hcltech", [("Bhadra Bhaskharan", "bhadra-shashidharan"), ("Anjusha P.C", "anjusha")]),
       ("Aditya Birla Lifestyle Brands", "aditya-birla-lifestyle", [("Krishna Priya Rajeev", "krishna-priya-rajeev"), ("Mrudhula Mohan E", "mrudhula-mohan"), ("Anagha M", "anagha"), ("Sona T.G", "sona"), ("Jinsiya", "jinsiya"), ("Thejin Kannipoyil", "thejin-kannipoyil")])]
BATCHES = [("MBA 2024–26 batch", [("Lenskart", "lenskart.svg", [("Anagha V.V", "anagha-vv"), ("Rizwana Seri", "rizwana-seri"), ("Krishnapriya", "krishnapriya"), ("Sreya C.K", "sreya-ck"), ("Raisal Martin", "raisal-martin"),
       ("Anarsha V", "anarsha"), ("Anagha K.K", "anagha-kk"), ("Karishma K", "karishma")])]), ("MBA 2023–25 batch", TOP)]
PACKAGE = {"Lenskart": "Package 3.5 LPA"}
def face(n, f):
    pic = f'<img src="/assets/img/placed/{f}.webp" alt="" width="240" height="240" loading="lazy" decoding="async">' if f else f'<i class="pini" aria-hidden="true">{"".join(x[0] for x in n.split()[:2])}</i>'
    return f"<li>{pic}<b>{n}</b></li>"
def pcard(co, w, tag="", cap=""):
    """One employer with the students it selected; long lists open with a button."""
    name = f'<span class="plogo{" on-navy" if LOGOS[co][1] else ""}">{logo_img(co)}</span>' if co in LOGOS else f'<span class="pname">{co}</span>'
    cls = (" full" if len(w) > 3 else "") + (" eight" if len(w) == 8 else "") + (" many" if len(w) > 8 else "") + (" five" if len(w) in (9, 10) else "")
    return f'<article class="pcard reveal{cls}"><h3 class="pco">{name}{f"<em>{tag}</em>" if tag else ""}</h3>{f"<p class=pcap>{cap}</p>" if cap else ""}<ul>{"".join(face(*x) for x in w)}</ul></article>'
def count(w): return f"{len(w)} student{'s' if len(w) > 1 else ''}"
MBA_CARDS = [(t, [pcard(co, w, PACKAGE.get(co) or count(w)) for co, _, w in cs]) for t, cs in BATCHES]
SAME = {"BBA", "B.Sc Cyber Forensics", "B.Tech CSE", "B.Tech ECE and EEE", "Mechanical Engineering"}      # notes that only repeat the heading above
def placed_cards(*keys, skip=()):
    rows = sorted((g for g in PLACED if g[0] in keys), key=lambda g: len(g[3]) <= 3)      # wide cards first, so small ones fill the last row
    return [pcard(co, w, count(w), "" if note in skip else note) for _, co, note, w in rows]
def placed_block(title, cards): return f'<h3 class="batch reveal">{title}</h3><div class="placed">{"".join(cards)}</div>'
MBA_BLOCKS = "".join(placed_block(t, c) for t, c in MBA_CARDS)
# which students belong to which course page
COURSE_PLACED = {"mba": "mba", "mba-ktu": "mba", "mba-mg-university": "mba", "bba": "bba", "bba-ktu": "bba", "bba-mg-university": "bba", "bsc-cyber-forensics": "cyber",
    "btech-computer-science-engineering": "cse", "btech-electronics-communication-engineering": "ece-eee", "btech-electrical-electronics-engineering": "ece-eee",
    "btech-mechanical-engineering": "mech", "diploma-mechanical-engineering": "mech dip", "diploma-electrical-electronics-engineering": "dip-eee dip", "diploma-automobile-engineering": "dip"}
def course_placed(slug):
    k = COURSE_PLACED[slug]
    if k == "mba": return MBA_BLOCKS + PLACED_BTN
    return f'<div class="placed">{"".join(placed_cards(*k.split()))}</div>' + PLACED_BTN
PLACED_BTN = f'<div class="btn-row">{A("See All Placements", "/placements")}</div>'
TOP_PLACED = f"""
<section class="sec alt" id="top-placements"><div class="wrap">
 {head("Jai Bharath School of Management Studies", "Our top placements")}
 {MBA_BLOCKS}{placed_block("BBA", placed_cards("bba", skip=SAME))}
</div></section>"""
GROUPS = [("B.Tech Computer Science and Engineering", ["cse"]), ("B.Tech ECE and EEE", ["ece-eee"]), ("Mechanical Engineering", ["mech"]), ("Polytechnic Diploma", ["dip-eee", "dip"]),
          ("BBA", ["bba"]), ("B.Sc Cyber Forensics", ["cyber"]), ("More placements across the group", ["all"])]
ALL_PLACED = f"""
<section class="sec alt" id="top-placements"><div class="wrap">
 {head("Our placements", "Our students. Their companies.")}
 <ul class="pstats reveal"><li><b>220+</b><span>students featured</span></li><li><b>30</b><span>employers</span></li><li><b>500+</b><span>placements in India and abroad</span></li></ul>
 {MBA_BLOCKS}{"".join(placed_block(t, placed_cards(*k, skip=SAME)) for t, k in GROUPS)}
 <p class="precruit reveal"><b>Also among our recruiters:</b> Tata, SBI, Honda (EVM), Maruti Suzuki and Incheon Kia.</p>
</div></section>"""
INST_PLACED = {"engineering": ["cse", "ece-eee", "mech"], "polytechnic": ["dip-eee", "dip"], "arts-and-science": ["cyber"]}
def placement_details(full, inst=""):
    """Placement block for the institution pages: each college shows its own students, the others the group's record."""
    if full: return TOP_PLACED
    if inst in INST_PLACED:
        return f"""
<section class="sec" id="placement-details"><div class="wrap">
 {head("Placement details", "Where our students work")}
 <div class="placed">{"".join(placed_cards(*INST_PLACED[inst]))}</div>
 <div class="btn-row">{A("View All Placements", "/placements")}{ENQ("Talk to the Placement Cell")}</div>
</div></section>"""
    rows = "".join(f'<li><b class="mono">{len(w):02d}</b><div><h3>{co}</h3><p>{", ".join(n for n, _ in w)}</p><span>{t}{", " + PACKAGE[co].lower().replace("lpa", "LPA") if co in PACKAGE else ""}</span></div></li>' for t, cs in BATCHES for co, _, w in cs)
    return f"""
<section class="sec" id="placement-details"><div class="wrap">
 <div class="hsplit reveal"><div><span class="eyebrow">Jai Bharath Group</span><h2>Placement details</h2></div><div><p>One placement cell supports students of every Jai Bharath institution, with 400+ placement associates and 250+ career mentors. Graduates have worked at {", ".join(EMP[:-1])} and {EMP[-1]}.</p></div></div>
 <h3 class="batch reveal">Recent placements, School of Management Studies (MBA)</h3>
 <ul class="plist reveal">{rows}</ul>
 <div class="btn-row">{A("View All Placements", "/placements")}{ENQ("Talk to the Placement Cell")}</div>
</div></section>"""

def course_page(slug, new=None, c=None):
    """One layout for every course: 2027-28 copy where it exists, joined with the first-version details."""
    combo = COMBO.get(slug)
    hero, o = PM.take(f"courses/{slug}", PM.course(slug)), "o-" + slug
    more = photo(PM.take(f"courses/{slug}", o), "wide") if o in C2.DIM else ""     # second photo, for the main courses
    secs, ids, faqs = [], set(), []       # (id, title, html)
    def add(title, inner, pair=None):
        i = C2.slug(title); k = i; n = 2
        while k in ids: k = f"{i}-{n}"; n += 1
        ids.add(k); secs.append([k, title, inner, pair])
    def add_faq(q, a):
        for x in faqs:
            if C2.norm(x[0]) == C2.norm(q):
                if C2.norm(re.sub("<.*?>", "", a)) not in C2.norm(re.sub("<.*?>", "", x[1])): x[1] += "<br><br>" + a
                return
        faqs.append([q, a])
    old = old_blocks(c) if c else ("", "")
    if new:
        body = []
        for h, bl in new.sections:
            if C2.kind(bl) == "faq" or (h.lower().startswith(("faq", "frequently", "more questions")) and len(bl) < 3):
                for t in C2.tokens(bl):
                    if t[0] == "q": add_faq(t[1], t[2])
                left = [b for b in bl if C2.tokens([b])[0][0] != "q"]
                if left: body.append((h, left))
            else: body.append((h, bl))
        body = in_copy_order(PARENT.get(slug, slug), body)
        if any(C2.norm(h) == "career options" for h, _ in body): old = (old[0], "")   # the new copy covers careers and further study
        for k, hs, inner in C2.course_sections(body):
            inner = [x + note(CAREER_NOTE) if C2.norm(t) == "career options" else x for t, x in zip(hs, inner)]
            if k == "pair": add(hs[0], inner[0], (hs[1], inner[1]))
            else:
                x = inner[0]
                if hs[0] == "Detailed overview": x, more = more + x, ""
                add(hs[0], x)
            if "What the programme covers" in hs and old[0]: add("Overview and syllabus", old[0]); old = ("",) + old[1:]
    if old[0]: add("Overview and syllabus", more + old[0]); more = ""
    if old[1]: add("Why choose it, careers and higher study", old[1])
    if slug in COURSE_PLACED: add("Where our students work", course_placed(slug))
    if slug in PATHWAYS: add("Choose your pathway", pathway_cards(PATHWAYS[slug]))
    rel = C2.combos_for(PARENT.get(slug, slug)) if not combo else []
    if rel: add("Add-on combinations", f'<div class="xgrid in">{"".join(combo_card(u, C2.addon_name(u)) for u in rel)}</div>')
    if not combo: add("Application fee", APP_FEE_BLOCK)
    add("How to apply", APPLY_BLOCK)
    if c:
        for q, a in c["faqs"]: add_faq(q, a)
    if faqs: add("Frequently asked questions", '<div class="faq">' + "".join(f"<details><summary>{esc(q)}</summary><p>{a}</p></details>" for q, a in faqs) + "</div>")
    # related
    if combo:
        base = C2.base_of(slug); sib = [u for u in COMBO if COMBO[u][0] == combo[0] and u != slug]
        links = f'<a href="/courses/{base}">{esc(COURSE[base].name)}<span>{I["arrow"]}</span></a>'
        add("More add-on routes", f'<div class="related">{links}</div><div class="xgrid in">{"".join(combo_card(u, C2.addon_name(u)) for u in sib)}</div>')
    else:
        r = (c and c["related"]) or [x["slug"] for x in COURSES if x["group"] == (c["group"] if c else "DIP") and x["slug"] != slug][:6]
        if slug in ("bba", "mba"): r = [x for x in ("bcom", "bca", "bba-honours", "bcom-honours", "mba-mg-university", "msw", "mca") if x not in PATHWAYS[slug] and x != slug][:4]
        add("Related courses", '<div class="related">' + "".join(f'<a href="/courses/{BY[s_]["slug"]}">{BY[s_]["name"]}<span>{I["arrow"]}</span></a>' for s_ in r) + "</div>")

    html_ = ""; n = 0; toc = ""
    for k, t, inner, pair in secs:
        n += 1; toc += f'<a href="#{k}">{esc(t)}</a>'
        if pair:
            k2 = C2.slug(pair[0]) + "-b"; toc += f'<a href="#{k2}">{esc(pair[0])}</a>'
            html_ += f'<section class="cpair"><article id="{k}"><h2><span class="n">{n:02d}</span>{esc(t)}</h2>{inner}</article><article id="{k2}"><h2><span class="n">{n+1:02d}</span>{esc(pair[0])}</h2>{pair[1]}</article></section>'; n += 1
        else: html_ += f'<section id="{k}" class="stack"><h2><span class="n">{n:02d}</span>{esc(t)}</h2>{inner}</section>'
    name = c["name"] if c else new.name.split(" (MG and KTU)")[0]
    if c:
        kv = [("Duration", c["duration"]), ("Entry", c["entry"]), ("Institution", c["inst"]), ("Application fee", APP_FEE)]; level = c["level"]; cta = c["buttons"]
    else:
        kv = [(a, b) for a, b in glance(new) if len(b) < 90][1:6] + [("Application fee", APP_FEE)]; level = combo[1] + " with add-on" if combo else ("Diploma" if slug == "lateral-entry" else GROUP_CRUMB["PG" if slug == "mba" else "UG"])
        cta = ["Apply Now", "Talk to Admissions"]
    side = f'''<aside class="aside-card"><div class="card"><span class="tag">{level}</span><h3>{esc(name)}</h3>
  <dl class="akv">{"".join(f"<div><dt>{a}</dt><dd>{esc(b)}</dd></div>" for a, b in kv)}</dl>
  <div class="abtns">{"".join(course_btn(b) for b in cta)}</div></div>
 <nav class="card toc" aria-label="On this page"><span class="tag">On this page</span><div class="toc-list">{toc}</div></nav></aside>'''
    if new:
        facts = c["facts"] if c and c["facts"] else [b for a, b in glance(new)[1:] if len(b) < 44][:4]
        cr = [("Courses", "/courses")] + ([(COURSE[C2.base_of(slug)].name.split(" (MG")[0], "/courses/" + C2.base_of(slug))] if combo else []) + [(esc(C2.addon_name(slug)) if combo else esc(name), None)]
        body = phero(new.h1, cr, sub=new.hero, lead=c.get("sub") if c and c.get("sub") != new.hero else None, btns=btns(new.buttons), facts=facts, eyebrow=level, img=hero)
        title, meta, kw, ld = new.title, new.meta, new.kw, [faq_ld([(q, re.sub("<.*?>", " ", a)) for q, a in faqs])]
    else:
        body = phero(c["h1"], [("Courses", "/courses"), (c["name"], None)], sub=c.get("sub"), btns=btns(["Apply Now", "Download Brochure", "Talk to Admissions"]), facts=c["facts"], eyebrow=GROUP_CRUMB[c["group"]], img=hero)
        title, meta, kw, ld = c["title"], c["meta"], c["kw"], [faq_ld([(q, re.sub("<.*?>", " ", a)) for q, a in faqs])] if faqs else []
    ld.append({"@context": "https://schema.org", "@type": "Course", "name": new.h1 if new else c["h1"], "description": meta,
               "provider": {"@type": "EducationalOrganization", "name": "Jai Bharath Group of Educational Institutions", "sameAs": "https://www.jaibharathengg.com/"}})
    body += f'<section class="sec"><div class="wrap course-layout"><div class="course-main">{html_}</div>{side}</div></section>'
    body += closing(new.close or f"Start your {combo[1] if combo else name} journey at Jai Bharath.", [(b, None, None) for b in new.close_btns]) if new else closing("Your future starts here.")
    page(f"courses/{slug}", title, meta, body, kw=kw, active="/courses", ld=ld)

for c in COURSES: course_page(c["slug"], COURSE.get(c["slug"]) or shared_copy(c["slug"]), c)
for u, new in COURSE.items():
    if u not in {c["slug"] for c in COURSES}: course_page(u, new)

# ================================================================== ADMISSIONS
ELIG = [("Polytechnic diploma", "SSLC or equivalent, eligible for higher studies"), ("UG degree", "Plus Two or equivalent, as the university prescribes"),
        ("B.Tech", "Plus Two with Physics, Mathematics and a prescribed third subject; KEAM norms"), ("Diploma in Health Inspector", "Plus Two or equivalent"),
        ("MBA", "Recognised degree and a valid KMAT, CMAT or CAT score"), ("MSW", "Recognised bachelor's degree")]
adm = phero("Admissions 2027–28", [("Admission", None)], lead="Eligibility, documents, steps and online application for admission to Jai Bharath, Ernakulam.", btns=A("Apply Online", "/apply") + ENQ("Request Counselling", "light")) + f'''
<section class="sec"><div class="wrap">
 {head("Eligibility at a glance", "Who can apply")}
 <div class="table-wrap reveal"><table class="data"><thead><tr><th>Programme</th><th>Basic qualification</th></tr></thead><tbody>{"".join(f"<tr><td><b>{a}</b></td><td>{b}</td></tr>" for a, b in ELIG)}</tbody></table></div>
</div></section>
<section class="sec tech-bg"><span class="glow2"></span><div class="wrap">
 {head("Steps", "Choose · Apply · Upload · Pay · Verify · Join", center=True)}
 <div class="grid g3">{"".join(f'<div class="card-dark reveal"><span class="mono" style="color:var(--sky-300);font-size:.8rem">STEP 0{i+1}</span><h3 style="margin-top:.5rem">{s}</h3><p>{d}</p></div>' for i, (s, d) in enumerate([
   ("Choose", "Choose your course."), ("Apply", "Fill the online application."), ("Upload", "Upload your documents."),
   ("Pay", "Pay the ₹1,000 application fee."), ("Verify", "Attend document verification."), ("Join", "Join Jai Bharath.")]))}</div>
</div></section>
<section class="sec"><div class="wrap split top">
 <div class="reveal"><span class="eyebrow">Seats</span><h2 style="margin:.8rem 0 1rem">How seats are allotted</h2><p>Admission may be through university allotment, government allotment or management quota, according to the programme. Where allotment registration is required, complete it as well as this application.</p>
 <div class="btn-row">{A("Apply Online", "/apply")}{ENQ("Request Counselling")}</div></div>
 <div class="card reveal" style="background:var(--mist)"><span class="tag">Documents</span><p class="mt-1" style="color:var(--text)">SSLC certificate, qualifying examination mark lists, transfer certificate, conduct certificate, identity proof, passport size photographs and category certificates where applicable.</p>{note(FEE_NOTE)}</div>
</div></section>'''
page("admissions", "Admission 2027–28 | Apply Online | Jai Bharath",
     "Eligibility, documents, steps and online application for admission to Jai Bharath, Ernakulam.", adm, kw="college admission 2027 Ernakulam, online admission Kerala")

sch = phero("Scholarships", [("Admission", "/admissions"), ("Scholarships", None)]) + f'''
<section class="sec"><div class="wrap split top">
 <div class="prose reveal"><p>Eligible students can apply for central, state and university scholarships, including merit, means-based, minority and reserved category schemes, as notified each year. Our office guides you on eligibility, documents, institutional verification and deadlines.</p>
 <div class="pills mt-2">{"".join(f'<span class="pill">{x}</span>' for x in ["Central", "State", "University", "Merit", "Means-based", "Minority", "Reserved category"])}</div></div>
 <div class="card reveal"><span class="tag">Keep ready</span>{lst(["Income certificate", "Community certificate where applicable", "Mark lists", "Bank passbook", "Identity proof"])}{ENQ("Ask About Scholarships", "primary")}</div>
</div></section>'''
page("scholarships", "Student Scholarships and Fee Support | Jai Bharath",
     "How Jai Bharath students can apply for government and university scholarships.", sch, active="/scholarships")

# ================================================================== PLACEMENTS
_pl = SITE["placements"]
PLACE_PARTNERS = partners_section(C2.render(next(b for h, b in _pl.sections if h == "Our Placement Partners")), "sec alt")
_pl.sections = [x for x in _pl.sections if x[0] != "Our Placement Partners"]
plc = phero("Placements and career support", [("Placements", None)], lead="We connect learning with work. With 400+ placement associates, students get opportunities to meet employers and prepare for selection.",
            btns=ENQ("Recruit With Us", "primary") + ENQ("Talk to the Placement Cell", "light")) + f'''
<section class="sec"><div class="wrap">
 <div class="fill">{"".join(f'<div class="card reveal"><div class="ico">{I[ic]}</div><h3 style="font-size:1rem">{t}</h3></div>' for t, ic in [
   ("Career counselling", "users"), ("Résumé and interview preparation", "doc"), ("Aptitude and communication training", "chart"), ("Internship guidance", "route"), ("Campus recruitment opportunities", "building")])}</div>
</div></section>
<section class="sec tech-bg" id="the-three-stage-journey"><span class="glow2"></span><div class="wrap">
 {head("Career Readiness Journey", "Three stages to launch")}
 <div class="journey reveal">
  <div class="step"><div class="num">01</div><h3>Foundation</h3><p>skills, communication and aptitude.</p></div>
  <div class="step"><div class="num">02</div><h3>Growth</h3><p>industry exposure, certifications, internships and mentoring.</p></div>
  <div class="step"><div class="num">03</div><h3>Launch</h3><p>placement orientation, recruiter interaction and campus drives.</p></div>
 </div>
 <div class="grid g4 mt-3">{"".join(f'<div class="card-dark reveal"><div class="ico">{I[ic]}</div><h3>{t}</h3></div>' for t, ic in [("E-Resume", "doc"), ("Job Fitment Analysis", "chart"), ("AI Internship Finder", "search"), ("AI Job Portal", "cpu")])}</div>
 <p class="mt-2 reveal">Digital career tools: E-Resume, Job Fitment Analysis, AI Internship Finder and AI Job Portal, with 250+ career mentors.</p>
</div></section>{ALL_PLACED}
<section class="sec"><div class="wrap">
 {head("Alumni at work", "Where our graduates have worked")}
 <div class="reveal">{marquee(EMP)}</div>
 <p class="mt-1 reveal">{", ".join(EMP + EMP_ALSO[:-1])} and {EMP_ALSO[-1]}.</p>
</div></section>{PLACE_PARTNERS}
<section class="sec"><div class="wrap split top">
 <div class="reveal"><span class="eyebrow">Career Enhancement Programme</span><h2 style="margin:.8rem 0 1rem">Fit, skill and readiness</h2><p>A job fitment analysis looks at cultural fit, individual abilities, emotional quotient and industry-related job suitability. Support also includes competency assessment and certification on completion, interview preparation, career and job mapping, job resources, E-Resume and guidance through the job search.</p>
 {note("Placement depends on student performance and employer selection.")}<div class="btn-row">{ENQ("Recruit With Us", "primary")}{ENQ("Talk to the Placement Cell")}</div></div>
 <div class="grid g2 reveal">{"".join(f'<div class="card"><h3 style="font-size:1rem">{t}</h3></div>' for t in ["Cultural fit", "Individual abilities", "Emotional quotient", "Industry-related job suitability", "Competency assessment and certification", "Interview preparation", "Career and job mapping", "Job resources"])}</div>
</div></section>'''
page("placements", "Placements and Career Guidance | Jai Bharath", "Career guidance, skill training and placement support for Jai Bharath students.", plc)

# ================================================================== CAMPUS
fac = phero("A campus built for learning", [("Campus", None), ("Facilities", None)], btns=ENQ("Book a Campus Visit", "primary")) + f'''
<section class="sec"><div class="wrap"><div class="grid g3">{"".join(f'<div class="card reveal"><div class="ico">{I[ic]}</div><h3>{t}</h3><p>{d}</p></div>' for t, d, ic in [
  ("Classrooms", "spaces for lectures, discussion and presentations.", "building"), ("Computer labs", "programming, data and security practice.", "cpu"),
  ("Engineering labs and workshops", "hands-on core engineering work.", "gear"), ("Library", "textbooks, reference works and a quiet place to study.", "book"),
  ("Student spaces", "places to meet, eat, play and collaborate.", "users"), ("Central library", "books, periodicals, journals, reference material and reading spaces.", "book"),
  ("Auditoriums", "main auditorium, mini auditorium and seminar hall.", "spark"), ("ATM", "a South Indian Bank ATM on campus.", "card"),
  ("Robotics and incubation", "Robotics and Automation Division and Innovate X Labs (JBTBI).", "robot")])}</div>
 <div class="btn-row">{ENQ("Book a Campus Visit", "primary")}</div></div></section>'''
page("facilities", "Campus Facilities and Labs | Jai Bharath", "Classrooms, laboratories, library and student spaces at the Jai Bharath campus.", fac)

hst = phero("Hostel and transport", [("Campus", None), ("Hostel and Transport", None)]) + f'''
<section class="sec"><div class="wrap split top">
 <div class="reveal">
  <div class="card"><div class="ico">{I["building"]}</div><h3>Hostel</h3><p>Separate in-campus serviced hostels are available for male and female students, with wardens, resident tutors, furnished accommodation and mess services.</p></div>
  <div class="card mt-1"><div class="ico">{I["bus"]}</div><h3>Transport</h3><p>College transport covers major cities in Ernakulam, Alappuzha and Thrissur. The campus is well connected to Cochin International Airport and Aluva railway station. Contact us for availability, routes and charges.</p></div>
 </div>
 <div class="card reveal"><h3>Hostel or transport enquiry</h3><p style="margin-bottom:1rem">Ask about accommodation and travel options.</p>
  <form novalidate class="form" data-enquiry="Thank you. We will contact you about availability, routes and charges.">
   <div class="field"><label>Name</label><input required name="name"></div><div class="field"><label>Mobile</label><input required type="tel" name="mobile" pattern="[0-9+ ]{{10,15}}"></div>
   <div class="field"><label>Place</label><input name="place"></div>
   <div class="field"><label>Hostel or Transport</label><select required name="need"><option value="">Select</option><option>Hostel</option><option>Transport</option></select></div>
   <button class="btn btn-primary" type="submit">Send Enquiry {I["arrow"]}</button></form></div>
</div></section>'''
page("hostel-transport", "Hostel and Transport Enquiry | Jai Bharath", "Ask about accommodation and travel options for Jai Bharath students.", hst)

life = phero("Life at Jai Bharath", [("Campus", None), ("Campus Life", None)], btns=A("View Gallery", "/gallery")) + f'''
<section class="sec"><div class="wrap split top">
 <div class="prose reveal"><p>A meaningful college experience goes beyond what students learn in class. Take part in JB Fest, our flagship technical fest, the annual arts fest, sports, workshops, seminars and industrial visits. The college has a National Service Scheme (NSS) unit for community outreach. Friendships grow through the JB Kootam student community.</p>
  <h3>Student achievements</h3><p>Every result, medal and stage performance starts with practice. We celebrate our students in academics, sports, arts and community service.</p></div>
 <div class="fill reveal">{"".join(f'<div class="card"><div class="ico">{I[ic]}</div><h3 style="font-size:1rem">{t}</h3></div>' for t, ic in [
  ("JB Fest — flagship technical fest", "cpu"), ("Annual arts fest", "spark"), ("Sports", "badge"), ("Workshops and seminars", "book"), ("Industrial visits", "building"), ("NSS unit", "heart"), ("JB Kootam", "users")])}</div>
</div></section>'''
page("campus-life", "Campus Life, Clubs and Events | Jai Bharath", "Arts, sports, clubs and community activities for students at Jai Bharath.", life)

GAL = [  # photographs of the college only
       ("Campus", "campus", "College building", "campus"),
       ("Campus", "campus", "Main gate", "gate"),
       ("Campus", "campus", "College lobby", "atrium"),
       ("Campus", "campus", "MBA welcome programme in the seminar hall", "auditorium"),
       ("Classrooms and Labs", "labs", "Computer lab", "computing"),
       ("Events", "events", "Graduation day, MBA 2023–25 batch", "convocation"),
       ("Events", "events", "Kerala Innovation Festival", "kif"),
       ("Events", "events", "Expert talk on the Union Budget", "finance"),
       ("Events", "events", "Industrial visit", "logistics"),
       ("Events", "events", "NIPM student chapter inauguration", "nipm"),
       ("Events", "events", "HR Symposium 2K26", "symposium"),
       ("Events", "events", "HR Symposium 2K26: student achievers", "achievers"),
       ("Events", "events", "NIPM student chapter: certificates", "nipmcert"),
       ("Events", "events", "Student volunteers at the HR Conclave", "hrconclave"),
       ("Events", "events", "Studio visit", "studio"),
       ("Events", "events", "Visit to IIM Kozhikode", "iimk"),
       ("Events", "events", "Industry immersion at TVS Motor Company", "tvs"),
       ("Events", "events", "Industry immersion programme, Bengaluru", "bangalore"),
       ("Events", "events", "Company visit in Bengaluru", "immersion"),
       ("Events", "events", "Industrial visit to Nitta Gelatin India", "nitta"),
       ("Events", "events", "Supply chain and logistics development programme", "logisticssdp"),
       ("Events", "events", "Supply chain study visit, Kochi", "ictt"),
       ("Events", "events", "FINQUEST 10X share trading simulation launch", "finquest"),
       ("Events", "events", "Vision to Impact masterclass", "masterclass"),
       ("Events", "events", "Soft skills training programme", "softskills"),
       ("Events", "events", "Dining etiquette and grooming session, Holiday Inn Kochi", "grooming"),
       ("Events", "events", "Union Budget 2026-27 review, Kochi", "budget"),
       ("Events", "events", "CII HR Conclave 2026", "conclave26"),
       ("Events", "events", "HR Symposium 2K26: panel guests", "hrpanel"),
       ("Events", "events", "HR Symposium 2K26: students and faculty", "sympogroup"),
       ("Events", "events", "Passing out ceremony, MBA 2024 batch", "passingout"),
       ("Events", "events", "Synerix 2K26, national management fest", "synerix"),
       ("Classrooms and Labs", "labs", "Stock exchange simulation game", "simulation"),
       ("Arts and Sports", "arts", "Dance at Synerix 2K26", "synerixdance"),
       ("Arts and Sports", "arts", "Onam celebration 2026", "onam26"),
       ("Arts and Sports", "arts", "Ethnic Day", "ethnic"),
       ("Arts and Sports", "arts", "Flavoura '26: music", "flavoura"),
       ("Arts and Sports", "arts", "Flavoura '26: food stall", "flavourafood"),
       ("Community", "community", "Conquest 2K26 outbound training", "conquest"),
       ("Community", "community", "Conquest 2K26: team game", "conquestgame"),
       ("Arts and Sports", "arts", "Classical dance at the HR Symposium", "dance"),
       ("Arts and Sports", "arts", "Onam celebration", "artsfest"),
       ("Arts and Sports", "arts", "Christmas celebration", "christmas"),
       ("Community", "community", "NSS camp: our volunteers", "nssgroup"),
       ("Community", "community", "NSS camp: candle night", "nsscamp"),
       ("Community", "community", "NSS volunteers at camp", "nssteam"),
       ("Community", "community", "Student life", "campuslife"),
       ("Community", "community", "New Year celebration", "newyear"),
       ("Community", "community", "Outbound training", "outbound"),
       ("Community", "community", "La Squadra outbound camp", "lasquadra"),
       ("Community", "community", "Christmas at La Squadra", "launch"),
       ("Events", "events", "New Year cake cutting", "confetti"),
       ("Events", "events", "Lighting the lamp", "lamp"),
       ("Events", "events", "On stage in the college hall", "awardstage"),
       ("Events", "events", "Memento presentation on stage", "award2"),
       ("Events", "events", "Memento presentation at the office", "award"),
       ("Events", "events", "Students at a professional session", "dining"),
       ("Classrooms and Labs", "labs", "Students in formal wear with faculty", "classsuit"),
       ("Classrooms and Labs", "labs", "Students and faculty in the college hall", "batch"),
       ("Arts and Sports", "arts", "Group photo with trophies", "troupe"),
       ("Community", "community", "Trip to Indriya Adventure Park, Cherai", "indriya"),
       ("Community", "community", "Alumni at La Squadra", "alumnimeet")]
gal = phero("Gallery", [("Campus", None), ("Gallery", None)], lead="Photos of the Jai Bharath campus, labs, events and student life.") + f'''
<section class="sec"><div class="wrap">
 <div class="tabs" data-tabs><button class="tab on" data-k="all">All</button>{"".join(f'<button class="tab" data-k="{k}">{t}</button>' for t, k in [("Campus", "campus"), ("Classrooms and Labs", "labs"), ("Events", "events"), ("Arts and Sports", "arts"), ("Community", "community")])}</div>
 <div class="gallery">{"".join(f'<figure class="gtile reveal" data-k="{k}" >{photo(im, small=True)}<span class="tg">{t}</span><figcaption>{cap}</figcaption></figure>' for t, k, cap, im in GAL)}</div>
</div></section>'''
page("gallery", "Campus Photo Gallery | Jai Bharath", "Photos of the Jai Bharath campus, labs, events and student life.", gal)

news = phero("News and events", [("News", None)]) + f'''
<section class="sec"><div class="wrap"><article class="news-feature reveal">
 <div class="nf-body"><div class="badge-row"><span class="tag">Admissions</span><span class="tag">2027–28</span><span class="nf-live mono"><i></i>Open now</span></div>
  <h2>Admissions open for 2027–28.</h2>
  <p>Applications are invited for degree, postgraduate, engineering and diploma programmes. Apply online or visit the admission office.</p>
  <div class="btn-row">{A("Apply Online", "/apply")}{A("Contact Us", "/contact", "ghost")}</div></div>
 <div class="nf-side tech-bg"><span class="glow2"></span>
  <span class="mono nf-k">// session</span><b class="nf-year mono">2027–28</b>
  <ul class="nf-list">{"".join(f'<li><span class="mono">{k}</span>{v}</li>' for k, v in [("01", "Degree"), ("02", "Postgraduate"), ("03", "Engineering"), ("04", "Diploma")])}</ul>
 </div>
</article></div></section>
<section class="sec alt"><div class="wrap">{head("Events", "Recent events")}
 <div class="ev-grid">{"".join(f'<article class="card pic-card reveal">{photo(PM.find("campus/news-and-events", t), small=True)}<div class="pc"><h3>{t}</h3><p>{d}</p></div></article>' for k, t, d in [
  ("tvs", "Industry immersion in Bengaluru", "In a three-day programme, MBA students visited iD Fresh Food, TVS Motor Company, Ashok Leyland and Mother Dairy."),
  ("iimk", "Visit to IIM Kozhikode", "MBA students explored the India Business Museum at IIM Kozhikode, followed by an industrial visit to RG Foods."),
  ("synerix", "Synerix 2K26", "Our national-level management fest, with more than 12 management and spot games."),
  ("finquest", "FINQUEST 10X", "A share trading simulation launched at the School of Management Studies, with an expert talk on investment strategies and saving habits."),
  ("symposium", "HR Symposium 2K26", "Hosted by the School of Management Studies with the NIPM Kerala Chapter, together with the inauguration of the NIPM student chapter."),
  ("hrconclave", "HR Conclave student volunteers", "Our MBA students volunteered at the HR Conclave of the NIPM Kerala Chapter on 26 and 27 June 2026 at Le Meridien, Kochi."),
  ("lasquadra", "La Squadra outbound camp", "MBA students, faculty and alumni came together for management games, sports, adventure and team activities."),
  ("studio", "Studio visit", "MBA students visited a television studio and met the host on the set.")])}</div>
</div></section>'''
page("news", "News, Events and Admission Notices | Jai Bharath", "Latest announcements, events and achievements from Jai Bharath.", news)

# ================================================================== DISCLOSURES / FAQ / CONTACT
acc = phero("Approvals and disclosures", [("About", "/about"), ("Approvals and Disclosures", None)]) + f'''
<section class="sec"><div class="wrap split top">
 <div class="prose reveal"><p>Institution-wise affiliation and approval documents, committees, anti-ragging information and grievance redressal.</p>
 {note("Ragging in any form is prohibited. Students may report concerns to the institution's anti-ragging committee or grievance cell.", warn=True)}</div>
 <div class="doc-list reveal" id="documents">{"".join(f'<a href="#" data-toast="This document will be published here soon.">{t}<span>PDF</span></a>' for t in ["Affiliation orders", "Approval letters", "Mandatory disclosure", "Committee details"])}</div>
</div></section>'''
page("accreditations", "Affiliations and Mandatory Disclosures | Jai Bharath", "Affiliation, approval and statutory information of Jai Bharath institutions.", acc)

faqp = phero("Frequently asked questions", [("Admission", "/admissions"), ("FAQ", None)]) + f'''
<section class="sec"><div class="wrap faq-layout"><aside class="ipanel reveal"><span class="glow2"></span><span class="eyebrow">Need help?</span><h3>Talk to our admissions team</h3><p>Answers about courses, eligibility, applications, payment and campus at Jai Bharath.</p>
 <div class="ip-contact"><span class="mono">Admissions</span><a href="tel:{ADMIT_TEL_L}">{I["phone"]}<span>{ADMIT_TEL}</span></a><a href="mailto:{EMAIL}">{I["mail"]}<span>{EMAIL}</span></a><a href="{WA_L}" target="_blank" rel="noopener">{I["wa"]}<span>WhatsApp: {WA}</span></a></div>
 <div class="ip-btns">{A("Apply Now", "/apply")}{ENQ("Request a Call Back", "light")}</div></aside><div>{faq([
 ("How do I apply?", "Click Apply Now, fill the form and upload documents."),
 ("Does paying online confirm my seat?", "No. Admission is confirmed after eligibility and document verification."),
 ("Is an add-on a separate degree?", "No. It is professional training taken alongside your degree."),
 ("How much is the application fee?", f"The application fee is {APP_FEE}. You can enter a coupon code on the payment page."),
 ("Can I visit before applying?", "Yes. Contact the admission office to arrange a visit.")])}</div></div></section>'''
page("faq", "Admission and Course FAQs | Jai Bharath", "Answers about courses, eligibility, applications, payment and campus at Jai Bharath.", faqp)

def tel(n): return re.sub(r"[^\d+]", "", n)
cards = [("Admissions", [ADMIT_TEL, PHONE, LAND], [EMAIL]), ("Arts and Science", ["0484 265 6388"], ["admission@jbasc.ac.in"]),
         ("Engineering", [ADMIT_TEL, LAND], [EMAIL]), ("Polytechnic", ["+91 81380 82120"], []), ("Social Work and Para Medicals", ["+91 89215 83695"], []),
         ("WhatsApp", [], [])]
def ccard(t, phones, mails):
    inner = "".join(f'<a href="tel:{tel(p)}">{p}</a>' for p in phones) + "".join(f'<a href="mailto:{m}">{m}</a>' for m in mails)
    if t == "WhatsApp": inner = f'<a href="{WA_L}" target="_blank" rel="noopener">{WA}</a>'
    return f'<div class="card reveal"><b>{t}</b>{inner}</div>'
con = phero("Contact us", [("Contact", None)], lead="We are happy to help students and parents choose the right course.",
            btns=ENQ("Send Enquiry", "primary") + A("Get Directions", MAPS, "light", False) + ENQ("Request a Call Back", "light")) + f'''
<section class="sec"><div class="wrap">
 <div class="card reveal" style="display:flex;gap:1.2rem;align-items:center;margin-bottom:22px;background:var(--grad-soft)"><div class="ico" style="margin:0">{I["pin"]}</div><div><b style="font-family:var(--font-head);color:var(--ink)">Address</b><p style="color:var(--text)">{ADDRESS}</p></div><div style="margin-left:auto">{A("Get Directions", MAPS, "ghost", False)}</div></div>
 <div class="grid g3 contact-cards">{"".join(ccard(*x) for x in cards)}</div>
</div></section>'''
page("contact", "Contact Jai Bharath | Arackappady", "Address, phone, email, directions and enquiry form for Jai Bharath admissions.", con)

# ================================================================== INSTITUTIONS
insts = phero("Jai Bharath Group of Educational Institutions", [("Institutions", None)], lead="One group, six places to learn. Choose the institution that matches your goal.", img=PM.find("institutions", PM.HERO)) + f'''
<section class="sec"><div class="wrap">{inst_tiles("institutions", "three")}</div></section>''' + placement_details(False).replace('class="sec"', 'class="sec alt"', 1)
page("institutions", "Institutions | Jai Bharath Group", "Explore the colleges and schools of Jai Bharath Group of Educational Institutions.", insts)


GROUP_ICON = {"UG": "book", "PG": "badge", "BTECH": "cpu", "DIP": "gear", "HEALTH": "heart"}
def course_card(c, label=None):
    return f"""<article class="ccard reveal"><a class="cc-img" href="/courses/{c["slug"]}" tabindex="-1" aria-hidden="true"><img src="/assets/img/photos/{(k := PM.course(c["slug"]))}-sm.webp" {C2.srcset(k, "(max-width:760px) 60vw, 420px")} alt="" loading="lazy" width="800" height="450"></a>
 <div class="cc-top"><span class="cc-ico">{I[GROUP_ICON[c["group"]]]}</span><span class="lv">{c["level"]}</span></div>
 <h3><a href="/courses/{c["slug"]}">{label or c["name"]}</a></h3>
 <div class="cc-meta"><div><span>Duration</span><b>{c["duration"]}</b></div><div><span>Eligibility</span><b>{c["entry"]}</b></div></div>
 <div class="acts"><a class="btn btn-ghost btn-sm" href="/courses/{c["slug"]}">View Course</a><a class="btn btn-primary btn-sm" href="/apply">Apply Now</a></div>
</article>"""

STEPS = '<div class="ig-group reveal"><div class="ig-head"><span class="eyebrow">How to apply</span><span class="mono ig-n">Choose · Apply · Upload · Pay · Verify · Join</span></div><ol class="stepper">' + "".join(
    f'<li><span class="mono">0{i+1}</span><b>{t}</b><p>{d}</p></li>' for i, (t, d) in enumerate([
    ("Choose", "Choose your course."), ("Apply", "Fill the online application."), ("Upload", "Upload your documents."),
    ("Pay", "Pay the ₹1,000 application fee."), ("Verify", "Attend document verification and join.")])) + '</ol></div>'

def inst_page(slug, h1, title, meta, kw, lead, groups, contact, btns, extra=""):
    total = sum(len(items) for _, items in groups)
    g = "".join(f'<div class="ig-group"><div class="ig-head"><span class="eyebrow">{lab}</span><span class="mono ig-n">{len(items):02d} programme{"s" if len(items) > 1 else ""}</span></div>'
                f'<div class="ig-cards">' + "".join(course_card(BY[s_], n) for n, s_ in items) + "</div></div>" for lab, items in groups)
    panel = f"""<aside class="ipanel reveal"><span class="glow2"></span>
 <span class="eyebrow">Institution</span><h3>{h1}</h3><p>{lead}</p>
 <div class="ip-stats"><div><b class="mono">{total:02d}</b><span>programmes</span></div><div><b class="mono">2027–28</b><span>admissions open</span></div></div>
 <div class="ip-contact"><span class="mono">Admission contact</span>{contact}</div>
 <div class="ip-btns">{btns}</div></aside>"""
    body = phero(h1, [("Institutions", "/institutions"), (h1.replace("Jai Bharath ", ""), None)], lead=lead, btns=btns) + f'''
<section class="sec"><div class="wrap {"inst-layout" if total < 3 else "inst-wide"}" id="courses">{panel}<div class="ig">{extra}{g}{STEPS}</div></div></section>'''
    page(f"institutions/{slug}", title, meta, body, kw=kw, active=f"/institutions/{slug}")

def cl(*items):
    out = ""
    for x in items:
        if "@" in x: out += f'<a href="mailto:{x}">{I["mail"]}<span>{x}</span></a>'
        else: out += f'<a href="tel:{tel(x)}">{I["phone"]}<span>{x}</span></a>'
    return out

inst_page("engineering", "Jai Bharath College of Engineering and Technology", "Jai Bharath College of Engineering and Technology",
  "AICTE approved, KTU affiliated engineering college offering B.Tech, BBA, BCA, MBA and MCA.", "engineering college, B.Tech college Ernakulam",
  "Approved by AICTE and affiliated to APJ Abdul Kalam Technological University.",
  [("Courses", [("AI and Machine Learning", "btech-ai-ml"), ("Computer Science and Engineering", "btech-computer-science"), ("CSE (Cyber Security)", "btech-cse-cyber-security"),
     ("CSE (Internet of Things)", "btech-cse-iot"), ("Civil", "btech-civil"), ("Mechanical", "btech-mechanical"), ("Electrical and Electronics", "btech-eee"), ("Electronics and Communication", "btech-ece"),
     ("BBA", "bba-ktu"), ("BCA", "bca-ktu"), ("MBA (Shipping and Logistics Management)", "mba-shipping-logistics"), ("MCA", "mca")])],
  cl(ADMIT_TEL, LAND, EMAIL), A("Apply Now", "/apply") + A("View Courses", "/courses?inst=Engineering+and+Technology", "ghost"))
inst_page("arts-and-science", "Jai Bharath Arts and Science College", "Jai Bharath Arts and Science College",
  "Arts and science college affiliated to Mahatma Gandhi University, with commerce, management, computing and social science degrees.", "arts and science college in Perumbavoor",
  "Affiliated to Mahatma Gandhi University, Kottayam. Courses: B.Com, BCA, MCA, B.Sc Computer Science, B.Sc Cyber Forensics and B.Sc Psychology.",
  [("Courses", [("BBA", "bba-mg-university"), ("B.Com", "bcom"), ("BCA", "bca"), ("B.Sc Computer Science", "bsc-computer-science"), ("B.Sc Cyber Forensics", "bsc-cyber-forensics"),
     ("B.Sc Psychology", "bsc-psychology"), ("BSW", "bsw"), ("MBA", "mba-mg-university"), ("MSW", "msw")])],
  cl("+91 75599 99197", "admission@jbasc.ac.in"), A("Apply Now", "/apply") + A("View Courses", "/courses?inst=Arts+and+Science", "ghost"))
inst_page("management-studies", "Jai Bharath School of Management Studies", "Jai Bharath School of Management Studies | MBA",
  "Management education with MBA programmes, projects and career preparation.", "MBA college in Perumbavoor",
  "Management education that links business concepts with cases, projects, internships and communication practice.",
  [("Courses", [("MBA", "mba-mg-university")])], cl(ADMIT_TEL, EMAIL), A("Apply for MBA", "/apply") + ENQ("Talk to Admissions"))
inst_page("social-work", "Jai Bharath School of Social Work", "Jai Bharath School of Social Work | BSW, MSW",
  "Study BSW and MSW with field work and community engagement at Jai Bharath.", "social work college Ernakulam, MSW admission Kerala",
  "Learn social work in the classroom and practise it in the community.",
  [("Courses", [("BSW", "bsw"), ("MSW", "msw")])], cl("+91 89215 83695"), A("Apply Now", "/apply") + A("View Courses", "/courses?inst=Social+Work", "ghost"))
inst_page("polytechnic", "Jai Bharath Polytechnic College", "Jai Bharath Polytechnic College | Diploma Courses",
  "Three-year diploma courses after Class 10 at Jai Bharath Polytechnic College.", "polytechnic college in Ernakulam, diploma after 10th",
  "Practical engineering diplomas for students after Class 10.",
  [("Courses", [("Computer", "diploma-computer-engineering"), ("Mechanical", "diploma-mechanical"), ("Civil", "diploma-civil"), ("Electrical and Electronics", "diploma-eee"),
     ("Automobile", "diploma-automobile"), ("Cyber Forensics and Information Security", "diploma-cyber-forensics")])],
  cl("+91 81380 82120"), A("Apply Now", "/apply") + A("View Diplomas", "/courses?level=Polytechnic+Diploma", "ghost"))
inst_page("para-medicals", "Jai Bharath Institute of Medical Sciences", "Jai Bharath Institute of Medical Sciences",
  "Health education at Jai Bharath, including the Diploma in Health Inspector.", "health inspector course Kerala",
  "Training for students who want to work in public health.",
  [("Courses", [("Diploma in Health Inspector", "diploma-health-inspector")])], cl("+91 89215 83695"), A("Apply Now", "/apply") + ENQ("Talk to Admissions"))

# ================================================================== ACADEMICS / COMMUNITY / WELFARE / IQAC
aca = phero("Academics at Jai Bharath", [("Academics", None)], btns=A("View All Courses", "/courses") + A("Apply Now", "/apply", "light"), img=PM.find("academics", PM.HERO)) + f'''
<section class="sec"><div class="wrap">
 <div class="reveal"><span class="eyebrow">Programme levels</span><div class="related mt-1" style="grid-template-columns:repeat(4,1fr)">{"".join(f'<a href="/courses?level={q}">{t}<span>{I["arrow"]}</span></a>' for t, q in [("Diploma", "Polytechnic+Diploma"), ("Undergraduate", "Undergraduate"), ("B.Tech", "B.Tech"), ("Postgraduate", "Postgraduate")])}</div></div>
 <div class="grid g3 mt-3">
  <div class="card reveal"><div class="ico">{I["book"]}</div><h3>How you learn</h3><p>Lectures, laboratory sessions, seminars, projects, internships and field work, as each course provides.</p></div>
  <div class="card reveal"><div class="ico">{I["chart"]}</div><h3>Assessment</h3><p>Internal evaluation and university or board examinations, following the rules of each programme.</p></div>
  <div class="card reveal"><div class="ico">{I["spark"]}</div><h3>Skill training</h3><p>Communication, aptitude, digital skills and add-on programmes on selected degrees.</p></div>
 </div>
 <div class="btn-row">{A("View All Courses", "/courses")}{A("Apply Now", "/apply", "ghost")}</div>
</div></section>'''
page("academics", "Academics | Courses and Learning at Jai Bharath", "Programmes, teaching methods, assessment and skill training at Jai Bharath.", aca)

com = phero("Community", [("Community", None)], lead="Education grows stronger when it serves people. Students are encouraged to take part in community service, awareness campaigns, social work field practice and environmental activity.",
            btns=ENQ("Join as Alumni", "primary") + A("Contact Us", "/contact", "light")) + f'''
<section class="sec"><div class="wrap"><div class="grid g3">
 <div class="card reveal"><div class="ico">{I["heart"]}</div><h3>Service</h3><p>Community service, awareness campaigns, social work field practice and environmental activity.</p></div>
 <div class="card reveal"><div class="ico">{I["users"]}</div><h3>Alumni</h3><p>Our network of more than 75,000 alumni is part of the Jai Bharath community. Alumni can share experience, mentor students and reconnect with the campus.</p></div>
 <div class="card reveal"><div class="ico">{I["shield"]}</div><h3>Parents</h3><p>Parents are partners in a student's progress. Contact the institution to discuss attendance, learning and wellbeing.</p></div>
</div><div class="btn-row">{ENQ("Join as Alumni", "primary")}{A("Contact Us", "/contact", "ghost")}</div></div></section>'''
page("community", "Community Engagement | Jai Bharath", "How Jai Bharath students learn through community service, social work and campus events.", com)

wel = phero("Student Welfare", [("Student Welfare", None)], btns=ENQ("Report a Concern", "primary") + A("View Scholarships", "/scholarships", "light")) + f'''
<section class="sec"><div class="wrap">
 {note("Anti-ragging: ragging is banned and punishable by law. Report any incident to the institution at once. National Anti-Ragging Helpline: <a href='tel:18001805522' style='font-weight:700'>1800-180-5522</a>.", warn=True)}
 <div class="fill mt-2">{"".join(f'<div class="card reveal"><div class="ico">{I[ic]}</div><h3>{t}</h3><p>{d}</p></div>' for t, d, ic in [
  ("Mentoring", "guidance on studies and career choices.", "users"),
  ("Anti-ragging", "ragging is banned and punishable by law. Report any incident to the institution at once. National Anti-Ragging Helpline: 1800-180-5522.", "shield"),
  ("Grievance redressal", "raise academic or campus concerns in writing with the principal's office.", "doc"),
  ("Safety and respect", "every student has the right to a campus free of harassment and discrimination.", "heart"),
  ("Scholarships", "help with information on government and institutional scholarship schemes.", "badge")])}</div>
 <div class="btn-row">{ENQ("Report a Concern", "primary")}{A("View Scholarships", "/scholarships", "ghost")}</div>
</div></section>'''
page("student-welfare", "Student Welfare and Support | Jai Bharath", "Mentoring, safety, grievance support and scholarships for Jai Bharath students.", wel)

iqac = phero("Internal Quality Assurance Cell (IQAC)", [("About", "/about"), ("IQAC", None)], lead="The IQAC works to make quality a daily habit across teaching, learning and student services.",
             btns=ENQ("Give Feedback", "primary")) + f'''
<section class="sec"><div class="wrap">{head("Focus areas", "Where quality is reviewed")}
 <div class="fill">{"".join(f'<div class="card reveal"><span class="mono" style="color:var(--sky);font-size:.8rem">0{i+1}</span><h3 style="font-size:1rem;margin-top:.5rem">{t}</h3></div>' for i, t in enumerate(["Curriculum delivery", "Student feedback", "Faculty development", "Academic audit", "Documentation of good practices"]))}</div>
 <div class="btn-row">{ENQ("Give Feedback", "primary")}</div></div></section>'''
page("iqac", "IQAC | Internal Quality Assurance at Jai Bharath", "How Jai Bharath reviews and improves teaching, learning and student support.", iqac)

# ================================================================== APPLY / PAY / STATUS
apply = phero("Online application", [("Admission", "/admissions"), ("Apply Online", None)], lead="Submit your admission application to Jai Bharath online.") + f'''
<section class="sec"><div class="wrap" style="max-width:900px">
<form novalidate id="wizard" class="card" style="padding:36px" data-next="/pay-fees">
 <div class="wizard-steps">{"".join(f'<div class="ws{" on" if i == 0 else ""}"><b>STEP 0{i+1}</b>{t}</div>' for i, t in enumerate(["Personal details", "Academic details", "Course and add-on", "Documents", "Review"]))}</div>
 <div class="wpanel on"><p class="req-note">Fields marked * are compulsory.</p><div class="form">
  <div class="row2"><div class="field"><label>Full name</label><input name="name" data-label="Full name" required></div><div class="field"><label>Date of birth</label><div class="dob"><select name="dob_d" data-skip required aria-label="Day"><option value="">Day</option>{"".join(f"<option>{d:02d}</option>" for d in range(1, 32))}</select><select name="dob_m" data-skip required aria-label="Month"><option value="">Month</option>{"".join(f"<option>{m}</option>" for m in ["January","February","March","April","May","June","July","August","September","October","November","December"])}</select><select name="dob_y" data-skip required aria-label="Year"><option value="">Year</option>{"".join(f"<option>{y}</option>" for y in range(2012, 1959, -1))}</select></div><input type="hidden" name="dob" data-label="Date of birth"></div></div>
  <div class="row2 one"><div class="field"><label for="ap-mobile">Contact number</label><input id="ap-mobile" type="tel" name="mobile" data-label="Contact number" data-kind="mobile" inputmode="tel" autocomplete="tel" maxlength="16" placeholder="10-digit mobile number" required></div><div class="field"><label for="ap-email">Email ID</label><input id="ap-email" type="email" name="email" data-label="Email ID" autocomplete="email" placeholder="name@example.com" required></div></div>
  <div class="row2 one"><div class="field"><label for="ap-aadhaar">Aadhaar card number</label><input id="ap-aadhaar" name="aadhaar" data-label="Aadhaar card number" data-kind="aadhaar" inputmode="numeric" autocomplete="off" maxlength="14" placeholder="0000 0000 0000" required></div><div class="field"><label>Parent or guardian name</label><input name="guardian" data-label="Parent or guardian"></div></div>
  <div class="field"><label>Place</label><input name="place" data-label="Place"></div>
 </div><div class="wnav"><span></span><button type="button" class="btn btn-primary" data-next>Continue {I["arrow"]}</button></div></div>
 <div class="wpanel"><div class="form">
  <div class="row2"><div class="field"><label>Qualifying examination</label><select name="qual" data-label="Qualifying examination" required><option value="">Select</option><option>SSLC / Class 10</option><option>Plus Two / VHSE</option><option>Diploma</option><option>Bachelor's degree</option><option>Working professional</option></select></div>
  <div class="field"><label>Board or university</label><input name="board" data-label="Board or university" required></div></div>
  <div class="row2"><div class="field"><label>Year of passing</label><input name="year" data-label="Year of passing" inputmode="numeric"></div><div class="field"><label>Marks / grade</label><input name="marks" data-label="Marks / grade"></div></div>
  <div class="field"><label>Entrance score (KEAM, KMAT, CMAT or CAT, if applicable)</label><input name="entrance" data-label="Entrance score"></div>
 </div><div class="wnav"><button type="button" class="btn btn-ghost" data-prev>Back</button><button type="button" class="btn btn-primary" data-next>Continue {I["arrow"]}</button></div></div>
 <div class="wpanel"><div class="form">
  <div class="field"><label>Course</label><select name="course" data-label="Course" required><option value="">Select a course</option>{COURSE_OPTIONS}</select></div>
  <div class="field"><label>Add-on (where offered)</label><select name="addon" data-label="Add-on"><option value="">No add-on</option>{"".join(f"<option>{x}</option>" for x in ["Aviation and Travel with Hospitality", "Aviation and Travel with Logistics", "Logistics, Supply Chain and Warehouse Management", "ACCA (9-paper exemption pathway)", "Data Science, AI and ML with Generative AI", "Ethical Hacking and Cyber Security with CCNA", "AI-Enabled Ethical Hacking", "Cyber Security and Forensics", "Hospital Administration"])}</select></div>
 </div><div class="wnav"><button type="button" class="btn btn-ghost" data-prev>Back</button><button type="button" class="btn btn-primary" data-next>Continue {I["arrow"]}</button></div></div>
 <div class="wpanel"><div class="form">
  <p>Documents: SSLC certificate, qualifying examination mark lists, transfer certificate, conduct certificate, identity proof, passport size photographs and category certificates where applicable.</p>
  <div class="field"><label>Upload documents</label><label class="upload"><input type="file" name="docs" data-label="Documents" multiple accept=".pdf,.jpg,.jpeg,.png"><span class="up-btn">{I["doc"]} Choose files</span><span class="up-name">No file chosen</span></label></div>
  <div class="field"><label>Passport size photograph</label><label class="upload"><input type="file" name="photo" data-label="Photograph" accept=".jpg,.jpeg,.png"><span class="up-btn">{I["image"]} Choose photo</span><span class="up-name">No file chosen</span></label></div>
 </div><div class="wnav"><button type="button" class="btn btn-ghost" data-prev>Back</button><button type="button" class="btn btn-primary" data-next>Review {I["arrow"]}</button></div></div>
 <div class="wpanel"><div class="review"><h3 style="margin-bottom:1rem">Review your application</h3><dl id="review-out"></dl></div>
  <label class="check mt-2"><input type="checkbox" id="declare" required><span>I confirm that the details given are true, and I accept the <a href="/terms" style="color:var(--navy);font-weight:600">Terms</a>, <a href="/privacy-policy" style="color:var(--navy);font-weight:600">Privacy Policy</a> and <a href="/refund-policy" style="color:var(--navy);font-weight:600">Refund Policy</a>.</span></label>
  <div class="wnav"><button type="button" class="btn btn-ghost" data-prev>Back</button><button type="submit" class="btn btn-primary">Submit and Continue {I["arrow"]}</button></div></div>
</form>
{note(FEE_NOTE)}
</div></section>'''
page("apply", "Apply Online | Jai Bharath Admissions", "Submit your admission application to Jai Bharath online.", apply, enquiry=False, active="/admissions")

PAY_URL = ""     # address of the payment gateway; while empty the form explains how to complete the payment
pay = phero("Pay your application fee", [("Admission", "/admissions"), ("Pay Fees", None)], lead=f"The application fee for Jai Bharath is {APP_FEE}. Enter a coupon code before you pay if you have one.") + f'''
<section class="sec"><div class="wrap paywrap">
<form novalidate id="payform" class="card paycard" data-gateway="{PAY_URL}">
 <div class="form">
  <div class="field"><label for="appno">Application code or registered mobile number</label><input id="appno" name="appno" data-kind="appcode" required autocomplete="off" placeholder="Code or mobile number"></div>
  <button type="button" id="pay-lookup" class="btn btn-ghost">Continue</button>
  <div id="pay-details" hidden>
   <h3>Payment summary</h3>
   <dl class="paysum">
    <div><dt>Reference</dt><dd id="pay-ref"></dd></div>
    <div hidden><dt>Name</dt><dd id="pay-name"></dd></div>
    <div hidden><dt>Course</dt><dd id="pay-course"></dd></div>
    <div><dt>Application fee</dt><dd class="mono">{APP_FEE}</dd></div>
    <div class="off" id="pay-off" hidden><dt>Coupon <b class="mono" id="pay-code"></b> <button type="button" id="coupon-x">Remove</button></dt><dd class="mono" id="pay-less"></dd></div>
    <div class="tot"><dt>Amount to pay</dt><dd class="mono" id="pay-total">{APP_FEE}</dd></div>
   </dl>
   <div class="coupon field"><label for="coupon">Coupon code</label><div class="cp-row"><input id="coupon" name="coupon" autocomplete="off" autocapitalize="characters" spellcheck="false" placeholder="Enter coupon code"><button type="button" class="btn btn-ghost" id="coupon-go">Apply Coupon</button></div><p class="cp-msg" id="coupon-msg" role="status"></p></div>
   <div class="pills mt-1"><span class="pill">UPI</span><span class="pill">Debit card</span><span class="pill">Credit card</span><span class="pill">Net banking</span></div>
   <button type="submit" class="btn btn-primary mt-2" id="pay-go">{I["shield"]} <span>Pay {APP_FEE}</span></button>
   <div class="callout" id="pay-soon" hidden><h3>Online payment is opening soon</h3><p>No money has been taken. To pay <b id="pay-soon-amt"></b> now, contact our admissions team and share your reference.</p><div class="btn-row"><a class="btn btn-primary" href="tel:{ADMIT_TEL_L}">Call {ADMIT_TEL}</a><a class="btn btn-ghost" href="{WA_L}" target="_blank" rel="noopener">WhatsApp</a></div></div>
  </div>
 </div>
</form>
{note("Payment alone does not guarantee admission. Admission is confirmed after eligibility and document verification.")}
</div></section>'''
page("pay-fees", "Pay Fees Online | Jai Bharath", "Secure online fee payment for Jai Bharath students.", pay, noindex=True, enquiry=False)

ok = f'''<section class="sec"><div class="wrap"><div class="status reveal"><div class="badge ok">{I["check"]}</div><h1 style="font-size:2.4rem">Payment received</h1>
<p class="mt-1">Thank you. Save your receipt and transaction ID. Admission is confirmed after eligibility and document verification.</p>
<div class="btn-row" style="justify-content:center"><a class="btn btn-primary" href="#" data-toast="Your receipt download will start here once payments are connected.">Download Receipt</a>{A("Back to Home", "/", "ghost")}</div></div></div></section>'''
page("payment/success", "Payment Successful | Jai Bharath", "Payment confirmation.", ok, noindex=True, enquiry=False, active="/pay-fees")
bad = f'''<section class="sec"><div class="wrap"><div class="status reveal"><div class="badge bad">{I["x"]}</div><h1 style="font-size:2.4rem">Your payment was not completed</h1>
<p class="mt-1">If money has left your account, do not pay again yet. Contact us with the transaction ID.</p>
<div class="btn-row" style="justify-content:center">{A("Try Again", "/pay-fees")}{A("Contact Support", "/contact", "ghost")}</div></div></div></section>'''
page("payment/failed", "Payment Not Completed | Jai Bharath", "Payment help.", bad, noindex=True, enquiry=False, active="/pay-fees")

# ================================================================== LEGAL
def pcards(items):
    return "".join(f'<div class="pcard reveal"><span class="mono pn">0{i+1}</span><p>{x}</p></div>' for i, x in enumerate(items))

def legal(path, h1, title, meta, blocks):
    body = phero(h1, [(h1[0].upper() + h1[1:], None)]) + f'<section class="sec"><div class="wrap"><div class="fill policy">{blocks}</div></div></section>'
    page(path, title, meta, body, enquiry=False)

legal("privacy-policy", "Privacy policy", "Privacy Policy | Jai Bharath", "How Jai Bharath collects, uses and protects personal information.", "".join(f'<div class="pcard reveal"><span class="mono pn">0{i+1}</span><h3>{a}</h3><p>{b}</p></div>' for i, (a, b) in enumerate([
 ("What we collect", "Details you enter in forms, such as your name, contact number, email ID and Aadhaar card number, documents you upload and basic website usage data."),
 ("Why", "Enquiries, admission processing, payments, student services and communication."),
 ("Payments", "Card, UPI and banking details are processed by our payment gateway provider."),
 ("Sharing", "Only with universities, boards, authorities and service providers as needed, or where the law requires. We do not sell personal data."),
 ("Children", "Applicants under 18 need a parent or guardian's consent."),
 ("Retention and security", "Data is kept only as long as needed for these purposes or by law, with reasonable safeguards."),
 ("Your choices", f'Write to <a href="mailto:{EMAIL}" style="color:var(--navy);font-weight:600">{EMAIL}</a> to see, correct or delete your information, or to withdraw consent.')])))
legal("terms", "Terms and conditions", "Terms and Conditions | Jai Bharath", "Terms for using the Jai Bharath website, applications and payments.", pcards([
 "Information submitted must be true and complete.", "Admission depends on eligibility, seats, verification and university or board rules.",
 "Payment alone does not guarantee admission.", "Courses, syllabi and fees may change as authorities or the institution notify.",
 "Website content may not be copied or reused without permission.", "Some pictures on this website are representative and do not show the Jai Bharath campus or its students. The photographs in the Gallery are from our college.", "Courts in Ernakulam district have jurisdiction."]))
legal("refund-policy", "Refund and cancellation", "Refund and Cancellation Policy | Jai Bharath", "How to cancel an admission and request a fee refund.", pcards([
 "Send a written cancellation request with your application number and receipt.",
 "Refunds follow the university, regulator and government rules in force on the date of the request.",
 "Deductions apply only as those rules and the published fee terms permit.",
 "Duplicate or excess payments are returned to the original payment method after verification."]) +
 f'<div class="pcard help reveal"><span class="mono pn">help</span><p>For help, write to <a href="mailto:{EMAIL}" style="color:#fff;font-weight:600">{EMAIL}</a> or call <a href="tel:{ADMIT_TEL_L}" style="color:#fff;font-weight:600">{ADMIT_TEL}</a>.</p></div>')

# ================================================================== RENDER
def rel_links(doc, path):
    depth = 0 if path == "" else path.count("/") + 1
    pre = "../" * depth
    def fix(m):
        attr, url = m.group(1), m.group(2)
        mm = re.match(r"([^?#]*)(.*)", url); p, rest = mm.group(1), mm.group(2)
        p = MOVED.get(p.rstrip("/"), p)
        if p.startswith("assets/"): target = pre + p
        elif p == "": target = pre + "index.html"
        else: target = pre + p.rstrip("/") + "/index.html"
        return f'{attr}="{target}{rest}"'
    doc = re.sub(r'(href|src|data-next)="/([^"]*)"', fix, doc)
    return re.sub(r'srcset="([^"]*)"', lambda m: 'srcset="' + re.sub(r"(^|, )/", lambda k: k.group(1) + pre, m.group(1)) + '"', doc)

def render(p):
    course_js = ""
    if p["head_extra"] == "FINDER":
        data = [dict(slug=c["slug"], name=c["name"], level=c["level"], duration=c["duration"], entry=c["entry"], inst=c["inst"], durN=c["durN"], f={k: v for k, v in c["f"].items() if k != "fee"}, url="/courses/" + c["slug"], img="/assets/img/photos/" + PM.course(c["slug"]) + "-sm.webp", icon=I[{"UG": "book", "PG": "badge", "BTECH": "cpu", "DIP": "gear", "HEALTH": "heart"}[c["group"]]],
                     keywords=" ".join(filter(None, [c.get("kw", ""), c.get("answer", ""), c.get("careers", ""), c.get("study", ""), c.get("h1", "")]))) for c in COURSES]
        course_js = f'<script>window.JB_COURSES={json.dumps(data, ensure_ascii=False)};window.JB_APPLY="/apply";</script>'
    robots = '<meta name="robots" content="noindex">' if p["noindex"] else ""
    ld = "".join(f'<script type="application/ld+json">{json.dumps(x, ensure_ascii=False).replace("</", "<" + chr(92) + "/")}</script>\n' for x in p["ld"])
    canon = f'<link rel="canonical" href="https://www.jaibharathengg.com{p["canonical"] or "/" + p["path"]}">'
    kw = f'<meta name="keywords" content="{esc(p["kw"])}">' if p["kw"] else ""
    doc = f'''<!DOCTYPE html>
<html lang="en">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{esc(p["title"])}</title>
<meta name="description" content="{esc(p["meta"])}">
{kw}{robots}{canon}
{ld}<meta property="og:title" content="{esc(p["title"])}"><meta property="og:description" content="{esc(p["meta"])}"><meta property="og:type" content="website">
<meta name="theme-color" content="#000F33">
<link rel="icon" href="/assets/img/favicon.png">
<link rel="preconnect" href="https://fonts.googleapis.com"><link rel="preconnect" href="https://fonts.gstatic.com" crossorigin>
<link href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600;700&family=JetBrains+Mono:wght@400;500;600&family=Sora:wght@500;600;700;800&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/assets/css/style.css?v={VER}">
</head>
<body>
{header(p["active"])}
<main id="main">
{p["body"]}
{ENQUIRY_SECTION if p["enquiry"] else ""}
</main>
{FOOTER}
{course_js}
<script src="/assets/js/main.js?v={VER}"></script>
</body>
</html>'''
    doc = rel_links(doc, p["path"])
    # JS data urls (inside JSON) are absolute — fix them for the finder page
    if course_js:
        pre = "../" * (p["path"].count("/") + 1)
        doc = re.sub(r'"url": "/courses/([^"]+)"', lambda m: f'"url": "{pre}courses/{m.group(1)}/index.html"', doc)
        doc = doc.replace('"img": "/assets/', f'"img": "{pre}assets/')
        doc = doc.replace('window.JB_APPLY="/apply"', f'window.JB_APPLY="{pre}apply/index.html"')
    out = os.path.join(ROOT, p["path"], "index.html")
    os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(doc)

def redirect(old, new):
    pre = "../" * (old.count("/") + 1)
    to = f"{pre}{new}/index.html"
    doc = f'''<!DOCTYPE html><html lang="en"><head><meta charset="utf-8"><title>Page moved | Jai Bharath</title><meta name="robots" content="noindex">
<link rel="canonical" href="https://www.jaibharathengg.com/{new}"><script>location.replace("{to}"+location.search+location.hash)</script>
<meta http-equiv="refresh" content="0;url={to}"></head><body><p>This page has moved. <a href="{to}">Open the new page</a>.</p></body></html>'''
    out = os.path.join(ROOT, old, "index.html"); os.makedirs(os.path.dirname(out), exist_ok=True)
    open(out, "w", encoding="utf-8").write(doc)

done = [p["path"] for p in PAGES]
assert len(done) == len(set(done)), "duplicate page path"
missing = [u for u in SITE if u not in done] + ["courses/" + u for u in COURSE if "courses/" + u not in done]
assert not missing, missing
PM.check()
for p in PAGES: render(p)
for a, b in MOVED.items(): redirect(a, b)
with open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8") as f:
    f.write('<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' +
            "".join(f'<url><loc>https://www.jaibharathengg.com/{p["path"]}</loc></url>\n' for p in PAGES if not p["noindex"]) + "</urlset>\n")
print(f"Built {len(PAGES)} pages into {ROOT}")
