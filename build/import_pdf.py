"""Import the two 2027-28 content PDFs into build/content.json.
usage: import_pdf.py <folder with pages.pdf and courses.pdf> <out.json>   (needs pymupdf)"""
import pymupdf, sys, json, re
base, out = sys.argv[1:3]

def lines(pdf):
    for pn, p in enumerate(pymupdf.open(pdf)):
        L = []
        tabs = [t for t in p.find_tables().tables]
        for t in tabs: L.append(dict(y=t.bbox[1], y1=t.bbox[1], x=t.bbox[0], table=t.extract(), page=pn))
        for b in p.get_text("dict")["blocks"]:
            for l in b.get("lines", []):
                sp = [s for s in l["spans"] if s["text"]]
                if not "".join(s["text"] for s in sp).strip(): continue
                x, y, x1, y1 = l["bbox"]
                if any(t.bbox[0] - 2 <= x and x1 <= t.bbox[2] + 6 and t.bbox[1] - 2 <= y and y1 <= t.bbox[3] + 2 for t in tabs): continue
                m = max(sp, key=lambda s: len(s["text"].strip()))
                o = sp[0]["origin"][1]
                L.append(dict(x=x, x1=x1, y=y, y1=o, size=round(m["size"]), head=m["font"].startswith("Carlito"), page=pn, table=None,
                              runs=[[s["text"].replace("\xa0", " "), "Bold" in s["font"]] for s in sp]))
        L.sort(key=lambda a: (round(a["y1"]), a["x"]))
        M = []
        for a in L:
            if M and not a["table"] and not M[-1]["table"] and abs(M[-1]["y1"] - a["y1"]) < 3: M[-1]["runs"] += a["runs"]; M[-1]["x1"] = a["x1"]; continue
            M.append(a)
        prev = None
        for a in M: a["first"] = prev is None; a["gap"] = 0 if prev is None else a["y1"] - prev; prev = a["y1"]; yield a

def join(s, t):
    s = s.rstrip()
    if not s: return t.lstrip()
    if re.search(r"\w-$", s) and t[:1].isalnum(): return s + t
    return s + " " + t.lstrip()
def add(dst, runs):
    for i, (t, b) in enumerate(runs):
        if dst and dst[-1][1] == b: dst[-1][0] = join(dst[-1][0], t) if i == 0 else dst[-1][0] + t
        else:
            if i == 0 and dst and not dst[-1][0].endswith((" ", "-")): dst[-1][0] += " "
            dst.append([t, b])
text = lambda runs: "".join(r[0] for r in runs)

def parse(pdf, src):
    pages, pg, sec, cur, last, lastx1 = [], None, None, None, None, 0
    def new(h):
        nonlocal sec
        sec = dict(h=h, blocks=[]); pg["sections"].append(sec)
    for a in lines(pdf):
        if a["table"]:
            rows = [[re.sub(r"\s+", " ", c or "").strip() for c in r] for r in a["table"]]
            sec["blocks"].append(dict(k="table", head=rows[0], rows=rows[1:])); last = "table"; continue
        t = text(a["runs"]).strip()
        if t == "Table of Contents": continue
        if a["head"] and a["size"] == 16:
            if last == "page": pg["name"] = join(pg["name"], t)
            else: pg = dict(src=src, name=t, page=a["page"] + 1, sections=[]); pages.append(pg); new("")
            last = "page"; continue
        if a["head"] and a["size"] == 14:
            if last == "h" and a["gap"] < 20 and not a["first"]: sec["h"] = join(sec["h"], t)
            else: new(t)
            last = "h"; continue
        if a["head"]:                                   # small heading inside a section
            if last == "sub" and a["gap"] < 17 and not a["first"]: cur[0][0] = join(cur[0][0], t)
            else: cur = [[t, True]]; sec["blocks"].append(dict(k="p", runs=cur, sub=1))
            last = "sub"; continue
        m = re.match(r"^\s*(•|\d+\.)\s*", text(a["runs"])) if a["x"] > 78 and a["x"] < 100 else None
        if m:
            k = "ul" if m.group(1) == "•" else "ol"; n = m.end(); runs = [list(r) for r in a["runs"]]
            while runs and n >= len(runs[0][0]): n -= len(runs[0][0]); runs.pop(0)
            if runs: runs[0][0] = runs[0][0][n:].lstrip()
            num = None if k == "ul" else int(m.group(1)[:-1]); bl = sec["blocks"][-1] if sec["blocks"] else None
            if last == "li" and bl["k"] == k and (k == "ul" or num == len(bl["items"]) + 1): bl["items"].append(runs)
            else: sec["blocks"].append(dict(k=k, items=[runs]))
            cur = runs; last = "li"; continue
        if last == "li" and a["x"] > 100: add(cur, a["runs"]) if cur else cur.extend(a["runs"]); continue
        prev = text(cur).rstrip() if cur and last == "p" else ""
        if last != "p": fresh = True
        elif a["first"]: fresh = prev.endswith((".", "?", "!", ":")) and (a["runs"][0][1] or lastx1 < 480)
        else: fresh = a["gap"] > 18
        if fresh: cur = [list(r) for r in a["runs"]]; sec["blocks"].append(dict(k="p", runs=cur))
        else: add(cur, a["runs"])
        last = "p"; lastx1 = a["x1"]
    return pages

if __name__ == "__main__":
    P = parse(f"{base}/pages.pdf", "site") + parse(f"{base}/courses.pdf", "course")
    json.dump(P, open(out, "w", encoding="utf-8"), ensure_ascii=False, separators=(",", ":"))
    print(len(P), "pages")
