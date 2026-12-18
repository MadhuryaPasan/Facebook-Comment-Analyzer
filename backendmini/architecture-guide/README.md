# Backend Mini documentation site

This folder contains the static documentation site for Backend Mini.

## Open the site

Open `index.html` in a browser. The site generator copies the PDF files into `assets/pdfs` so the Pages artifact contains the previews and downloads.

## Pages

- `documentation-map.html`: tutorials, how-to guides, reference, and explanations
- `c4.html`: system context, application, component, and code views
- `openapi.html`: live API reference and downloadable schema

- `for-teams.html`: service scope and report meanings
- `getting-started.html`: Page token, environment, Ollama, and startup steps
- `api-reference.html`: routes, parameters, examples, response models, errors, and request flows
- `architecture.html`: folder map and interactive component diagram
- `graph-client.html`: Meta client methods, models, pagination, fields, and errors
- `comment-report.html`: report input, classification, output, and limits
- `developer-guide.html`: steps to add endpoints and change models
- `code-review.html`: current findings and suggested follow-up
- `resources.html`: PDF previews and GitHub Pages setup

## Update the site

`build_site.py` generates the HTML pages and assets. It uses the diagrams in the existing HTML pages as its source. Update the source content in the script, then run:

```powershell
python build_site.py
```

The new page content and overview diagram are in `documentation_pages.py`.

After a route or model changes, export the current OpenAPI schema from the repository root.

```powershell
uv run --project backendmini python backendmini/architecture-guide/export_openapi.py
```

Check the generated pages and links before you commit them. Update the site when the backend routes, models, or behavior change.

## GitHub Pages

The repository stores the site under `backendmini/architecture-guide`. The workflow uploads that folder as the artifact root. Set the Pages source to **GitHub Actions** and use this upload path in the workflow.

`backendmini/architecture-guide`

The site URL is:

`https://madhuryapasan.github.io/Facebook-Comment-Analyzer/`

The site is static. It does not need a build service.
