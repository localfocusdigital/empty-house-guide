# Empty House Guide

Static site about looking after a house nobody is living in. No dependencies: `python3 build.py` writes `dist/`.

- `content/` holds one file per page. Lines above `---` are settings, the rest is HTML.
- `static/` holds the styles, scripts, fonts and ZIP code coordinates.
- `config.json` holds the site address and optional account IDs. Blank values switch their feature off.
- Pushing to `main` publishes to GitHub Pages. For another host, set the build command to `python3 build.py` and the output folder to `dist`.

Forecasts come from the National Weather Service API and are fetched by the visitor's browser. ZIP coordinates come from the `zipcodes` Python package (MIT). Barlow is licensed under the SIL Open Font License.
