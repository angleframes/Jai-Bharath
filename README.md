# Jai Bharath website (local build)

Static site, 63 pages, built from the "Jai Bharath Website Final Copy" PDF.

- View: `python3 -m http.server 8765` in this folder, then open http://localhost:8765
  (or open `index.html` directly — all links are relative).
- Edit content: `build/build.py` (pages) and `build/courses.py` (30 course pages), then run `python3 build/build.py`.
- Styles: `assets/css/style.css` · Scripts: `assets/js/main.js` · Logo: `assets/img/`.

Still needed before going live: real campus photos (gallery uses placeholders), LinkedIn / YouTube / X links,
office hours, brochure PDFs, disclosure documents, and a backend for forms and the payment gateway.
