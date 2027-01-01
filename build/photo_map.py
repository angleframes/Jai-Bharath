# -*- coding: utf-8 -*-
"""
Every photo on the site, chosen by hand: page -> heading -> photo.
"a+b" puts two photos under each other beside a long text. A photo belongs to one place only; the build stops
when a heading has no photo, when a photo here is never shown, or when one is used twice.
"""
HERO = "(hero)"
MAP = {
 "": {
  "Welcome to Jai Bharath": "campus+classsuit",
  "A course for every stage": "pathway", "Six institutions, one campus": "w-campus", "Career-focused add-ons": "w-addon", "Career guidance from the first year": "w-guide",
  "Mentors who follow your progress": "mentor", "A place to build ideas": "w-ideas", "Life on campus": "artsfest", "A 25-year record": "convocation",
  "Programmes After Class 10": "h-stages1+h-stages2",
  "Years of Academic Excellence": "n-years", "Alumni Network": "batch", "Placement Associates": "n-assoc", "Career Mentors": "n-mentor",
  "Computer Science and Artificial Intelligence": "x-cs", "Cyber Security and Digital Forensics": "x-cyber", "Core Engineering": "x-core", "Electronics, Communication and Internet of Things": "x-ece",
  "Management, Commerce and Finance": "x-com", "Aviation, Logistics and Digital Marketing": "x-avi", "Social Work and Psychology": "x-sw", "Public Health": "x-health",
  "How We Teach": "h-teach", "Campus Facilities": "h-facil", "Student Life at": "christmas", "Community and Social": "community", "Meet Our Alumni": "passingout", "Leadership and Quality": "h-quality",
  "Student achievements": "achievers", "Campus gallery": "onam26", "Clubs and campus life": "flavoura", "Latest from campus": "lamp",
 },
 "about": {HERO: "sympogroup", "Our story": "management", "The foundation behind": "auditorium", "Vision": "a-vision", "Mission": "a-mission", "How we teach": "masterclass+a-teach", "Our six institutions": "a-six",
  "Approvals and affiliations": "a-approv", "What makes the group": "a-differ", "Looking ahead": "a-ahead", "Our Location": "a-loc", "Our Leadership": "award", "Our Approach to Teaching": "a-approach",
  "Our Commitment to Career": "dining", "Our Commitment to Innovation": "kif", "Our Commitment to Community": "campuslife", "Why Families Trust": "a-families", "Meet the Admissions": "admission"},
 "about/messages": {HERO: "m-hero", "Message from the Management": "award2+awardstage", "Message from the Academic": "m-acad1+m-acad2", "What the leadership": "m-resp1+m-resp2", "A note for parents": "m-parents", "A note for students": "m-students"},
 "academics/all-courses": {"B.Tech programmes": "l-btech", "Management programmes": "l-mgmt", "Arts and science": "l-arts", "Social work": "l-sw", "Polytechnic": "weld", "Health diploma": "l-health", "What every programme": "l-incl"},
 "academics": {HERO: "ac-hero"},
 "accreditations": {HERO: "ap-hero", "Why approvals matter": "ap-why", "Documents available": "ap-docs", "Anti-ragging": "ap-ragging", "How to verify": "ap-verify", "What the approvals mean": "ap-mean"},
 "admission/faq": {HERO: "counsel", "About the institutions": "q-inst", "Eligibility": "q-elig", "Application and documents": "q-docs", "Courses and add-ons": "q-courses", "Campus life": "troupe", "Placements and careers": "q-place", "Payments and scholarships": "q-pay", "Contact": "q-contact"},
 "admission/how-to-apply": {HERO: "y-hero", "Step 1": "y-choose", "Step 2": "y-online", "Step 4": "y-complete", "Step 5": "y-verify", "Hostel and transport": "y-hostel", "Payments": "y-pay", "Tips for": "y-tips", "Help is available": "y-help"},
 "admission/pay-fees": {HERO: "f-hero", "Who can pay": "f-who", "Before you pay": "f-before", "Receipts for income": "f-tax", "Receipts": "f-recv", "Safety tips": "f-safe", "If a payment fails": "f-fail", "Education loans": "f-loan", "Contact for payment": "f-help"},
 "admission/scholarships": {HERO: "s-hero", "Why financial support": "s-why", "How to ask": "s-ask1+s-ask2", "Documents to keep": "s-docs", "Questions to ask": "s-quest", "Our approach": "s-appr", "Student welfare": "s-mentor"},
 "campus/campus-life": {HERO: "conquest", "Why campus life": "outbound", "Workshops and seminars": "softskills", "Industrial visits": "nitta", "JB Fest": "techfest", "Annual arts fest": "synerixdance", "Cultural programmes": "ethnic", "Sports": "sports",
  "NSS and community": "nsscamp", "Clubs and student": "flavourafood", "Innovation and": "cl-innov", "Personality": "conquestgame", "Student voice": "cl-voice"},
 "campus/facilities": {HERO: "fa-hero", "Why facilities": "fa-why", "Central library": "library", "Auditoriums": "seminarhall", "Laboratories": "computing", "Innovation environment": "fa-innov", "Hostels": "hostel", "Transport": "transport",
  "Sports": "fa-sports", "Banking": "fa-atm", "Safety": "fa-guard", "Digital": "fa-digital", "Visit the campus": "fa-visit"},
 "campus/hostel-and-transport": {HERO: "ho-hero", "Why choose": "ho-why1+ho-why2", "Rooms": "ho-room", "Mess": "ho-mess", "Wardens": "ho-warden", "Hostel rules": "ho-rules", "Safety": "ho-safe", "Transport": "ho-bus", "Routes": "ho-routes",
  "For day scholars": "ho-day", "For parents": "ho-parents", "How to apply": "ho-apply"},
 "campus/news-and-events": {HERO: "indriya", "Industry immersion": "tvs", "Visit to IIM": "iimk", "Synerix": "synerix", "FINQUEST": "finquest", "HR Symposium": "symposium", "HR Conclave": "hrconclave", "La Squadra": "lasquadra", "Studio visit": "studio",
  "Share your news": "ne-share", "Stay updated": "conclave26"},
 "campus/gallery": {HERO: "bigcamp", "Photo permissions": "artclub", "Virtual and in-person": "umbrellas"},
 "community": {HERO: "nssgroup", "Our belief": "co-belief", "tile": "co-tile", "NSS unit": "nssteam", "Outreach": "co-outreach", "Social work fieldwork": "co-field", "Technology for good": "co-tech", "Public health": "co-health", "Alumni community": "alumnimeet",
  "Partnerships": "co-partner", "How to take part": "co-neigh"},
 "contact": {HERO: "k-hero", "Campus address": "atrium", "Visit the campus": "k-visit", "How to reach": "k-reach", "What to ask": "k-ask", "Send an enquiry": "k-phone", "Quick links": "k-links"},
 "institutions": {HERO: "in-hero"},
 "institutions/arts-and-science": {HERO: "ar-hero", "About the college": "ar-about", "Why choose": "ar-why1+ar-why2", "B.Com": "ar-com", "BCA": "ar-bca", "B.Sc Computer": "ar-cs", "B.Sc Cyber": "ar-cf", "B.Sc Psych": "ar-psy", "Learning approach": "ar-learn",
  "Skills graduates": "ar-skill", "Careers and": "ar-career", "Placement support": "ar-place", "Campus and student": "ar-life", "Admission 2027": "ar-adm"},
 "institutions/engineering": {HERO: "en-hero", "About the college": "en-about", "Computer Science and Engineering (Cyber": "en-cyber", "Computer Science and Engineering (Internet": "en-iot", "Computer Science and Engineering": "en-cse", "Artificial": "en-aiml",
  "Civil": "en-civ", "Mechanical": "en-mech", "Electrical": "en-eee", "Electronics": "en-ece", "Learning environment": "en-learn", "tile": "en-tile", "Innovation": "incubator", "Career readiness": "en-career", "Careers after": "en-after",
  "Campus and student": "en-life", "Admission 2027": "en-adm"},
 "institutions/management-studies": {HERO: "mg-hero", "About the school": "mg-about", "Marketing": "marketing", "Finance": "budget", "Human Resources": "hrpanel", "Operations": "logistics", "Business Analytics": "analytics", "Shipping": "ictt",
  "Career-focused": "logisticssdp", "Why choose": "immersion+mg-why", "How the MBA": "simulation", "BBA pathways": "mg-bba", "Skills graduates": "mg-skill", "Careers after": "mg-career", "Placement support": "grooming", "Campus and student": "newyear", "Admission 2027": "mg-adm"},
 "institutions/para-medicals": {HERO: "pm-hero", "About the institute": "medlab", "What a health": "health", "Why choose": "pm-why1+pm-why2", "What you will": "medsci", "Skills graduates": "pm-skill", "Career pathways": "pm-career", "Learning approach": "pm-learn",
  "Placement and": "pm-place", "Campus and student": "pm-life", "Admission 2027": "pm-adm"},
 "institutions/polytechnic": {HERO: "po-hero", "About the college": "po-about", "Why choose": "po-why1+po-why2", "Computer": "po-comp", "Mechanical": "po-mech", "Civil": "po-civ", "Electrical and": "po-eee", "Automobile": "po-auto", "Cyber": "po-cyb", "Lateral": "po-lat",
  "Diploma in EEE": "po-wp", "Learning approach": "po-learn", "Skills diploma": "po-skill", "Careers after": "po-career", "Placement support": "po-place", "Campus and student": "po-life", "Admission 2027": "po-adm"},
 "institutions/social-work": {HERO: "so-hero", "About the school": "so-about", "Medical and": "so-med", "Family and": "so-fam", "Urban and": "so-dev", "Career-focused": "so-addon", "What you will": "so-study", "Skills graduates": "so-skill", "Careers after": "so-career",
  "Community and": "so-serve", "Placement support": "so-place", "Campus and student": "so-life", "Admission 2027": "so-adm"},
 "iqac": {HERO: "iq-hero", "What an IQAC": "iq-what", "Why it matters": "iq-why", "How the cycle works": "iq-cyc1+iq-cyc2", "Student feedback": "iq-feed", "Faculty dev": "iq-fd", "Academic audit": "iq-audit", "Documenting": "iq-doc", "Reports": "iq-rep", "How the IQAC": "iq-conn"},
 "placements": {HERO: "placement", "Placement Support": "pl-support", "100% Placement": "pl-assist", "Companies Where": "pl-comp", "The Career Enhancement": "pl-cep", "The People": "pl-people", "Internships": "pl-intern", "Entrepreneurship": "pl-entre", "Alumni Network": "pl-alum", "How to Prepare": "pl-mock"},
 "student-welfare": {HERO: "wf-hero", "Our commitment": "wf-commit", "tile": "wf-tile", "Mentoring": "wf-mentor", "Anti-ragging": "wf-ragging", "Grievance": "wf-griev", "Hostel": "wf-hostel", "Academic": "wf-acad", "Counselling": "wf-counsel", "Career": "wf-career",
  "Inclusion": "wf-incl", "Discipline": "wf-disc", "Scholarships": "wf-schol", "Parent": "wf-parent", "Safety": "wf-safety"},
}
# photos on the six institution tiles: home page, institutions page
TILES = {"": ["ti-eng", "ti-arts", "ti-mgmt", "ti-sw", "ti-poly", "ti-med"], "institutions": ["it-eng", "it-arts", "it-mgmt", "it-sw", "it-poly", "it-med"]}

# one photo per course; it is also the photo on every card that opens the course. Courses not named here use c-<course>
COURSE = {
 "bba": "bbapresent", "bba-ktu": "bbaproject", "bca": "mcalab", "btech-computer-science-engineering": "appdev", "bsc-cyber-forensics": "forensics", "bsc-psychology": "psychology", "bcom": "commerce", "bsw": "socialwork",
 "btech-cse-cyber-security": "cybersecurity", "btech-cse-internet-of-things": "iot", "btech-civil-engineering": "civil", "btech-mechanical-engineering": "cnc", "btech-electrical-electronics-engineering": "electrical",
 "btech-electronics-communication-engineering": "ecelab", "diploma-mechanical-engineering": "polytechnic", "diploma-automobile-engineering": "automobile", "diploma-health-inspector": "foodcheck", "bba-aviation-airport-management": "aviation",
 "bba-digital-marketing-media-creation": "mg-mkt", "btech-mechanical-robotics-industrial-automation": "automation", "btech-cse-networking-security": "network", "btech-mechanical-qa-qc-ndt": "inspection", "bca-ai-data-science": "datascience",
 "btech-cse-robotics-cybersecurity-ai": "robotics", "btech-eee-robotics-industrial-automation": "ailab"}

used = set()                     # (page, heading) already asked for
shown = {}                       # photo -> page where it stands
def find(page, title):
    """The photo for a heading: an exact name first, then the longest beginning that fits."""
    m = MAP.get(page, {}); t = title.strip().rstrip(".:?")
    k = next((k for k in sorted(m, key=len, reverse=True) if t == k or t.startswith(k)), None)
    if k is None: raise SystemExit(f"no photo chosen: {page or 'home'} -> {title}")
    used.add((page, k)); return take(page, m[k])
def take(page, key):
    for x in key.split("+"):
        if x in shown: raise SystemExit(f"photo {x} is used twice: {shown[x]} and {page or 'home'}")
        shown[x] = page or "home"
    return key
def course(u): return COURSE.get(u, "c-" + u)
def check():
    left = [(p, h) for p, m in MAP.items() for h in m if (p, h) not in used]
    if left: raise SystemExit(f"photo chosen for a heading that is not on the page: {left}")
