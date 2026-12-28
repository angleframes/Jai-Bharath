# Jai Bharath website

Static site, 150 pages, built from three PDFs: "Website Final Copy", "Website Content 2027-28 All Pages" and "All Course Pages SEO Content Expanded".

- View: `python3 -m http.server 8765` in this folder, then open http://localhost:8765 (all links are relative).
- Build: `python3 build/build.py`
- Pages: `build/build.py` · First-version course details: `build/courses.py`
- 2027-28 copy: `build/content.json` (text) and `build/content.py` (layouts). `build/import_pdf.py` reads the PDFs.
- Writer notes in the copy (remarks about pages, missing details) are left out: see `NOTE_*` in `build/content.py`.
- Photos: `assets/img/photos/NAME.webp` (1280×720) and `NAME-sm.webp` (640×360).
  All are AI-made illustrative images. Replace a file with a real photo of the same name and size, then
  remove the "Illustrative image" label in `photo()` in `build/content.py` and the note on the gallery page.
- Old URLs (for example `/courses/btech-civil`) redirect to the 2027-28 URLs. See `MOVED` in `build/build.py`.

Still needed: real campus photos, partner logos, LinkedIn / YouTube / X links, office hours, brochure PDFs,
disclosure documents, and a backend for the forms and the payment gateway.

- Company logos: files in `assets/img/logos/`, mapped to names in `LOGOS` in `build/build.py`. Only companies named in the college's copy are shown.
- `build/import_pdf.py` reads the revised 2027-28 PDFs; its career, study, home and placement sections were merged by hand into `build/content.json`, so do not overwrite that file with raw output.
