# MAO Research Group Website

This repository hosts the source code for the **MAO Research Group website**, maintained by the **Institute of Marine Engineering (CNR-INM)**.

🌐 **Live website:**
https://cnr-inm-mao.github.io/

The website is built using **MkDocs** with the **Material theme**, and automatically deployed via **GitHub Pages**.

## Structure

```
docs/        # Website pages (Markdown)
assets/      # Images, logos, and CSS
mkdocs.yml   # Site configuration
```

## Development

From the repository root, install the dependencies and regenerate the publication pages and data before starting a local preview:

```bash
pip install mkdocs mkdocs-material "bibtexparser>=1.4,<2"
python scripts/generate_publications.py
mkdocs serve
```

Then open:

```
http://127.0.0.1:8000
```

For a local production build:

```bash
python scripts/generate_publications.py
mkdocs build
```

Publication records are maintained in `data/publications.bib`, `data/conference.bib`, and `data/books.bib`. Run `python scripts/generate_publications.py` again after changing these sources, including while `mkdocs serve` is running. The generator synchronizes the publication lists, overview counts, and BibTeX/JSON assets; MkDocs alone does not regenerate them. The GitHub Actions workflow runs this generation step automatically before building the site.

## News and upcoming events

Edit `data/news.yml` to add an editorial news item, including its ISO date, category, title, summary and source URL. Optional image, additional link, event dates and submission deadline are supported. The MkDocs hook `scripts/generate_news.py` renders the five latest entries and upcoming events on Home, and the complete archive on News. The build automatically queries the configured public GitHub repositories for stable major/minor software releases; curated release entries remain available if the API is unreachable. Patch releases can be selected manually. The daily scheduled build (04:17 UTC), as well as regular pushes, refreshes external releases and expired event notices. Restart the local preview or rebuild after editing the YAML source. No additional dependencies beyond MkDocs are required.

## License

The source code of this website is released under the MIT License.

All website content (texts, images, and logos) is © MAO Research Group – CNR-INM unless otherwise stated.

