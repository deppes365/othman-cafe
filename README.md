# Othman Cafe & Grill + Omni Cigar Lounge website

- `site/` is the live website (`index.html` cafe, `omni.html` lounge). GitHub Pages serves the `gh-pages` branch, a copy of `site/`.
  To publish changes: commit on `main`, then run `git push origin main && git subtree push --prefix site origin gh-pages`.
- `design-source/` holds the canvas design pages. After changing them, run `python3 build.py` to rebuild `site/`.
- `python3 serve.py` previews the site at http://localhost:8080.
