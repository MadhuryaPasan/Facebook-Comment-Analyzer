# Backend Mini documentation site

This folder contains the static documentation site for Backend Mini.

## Open the site

Open `index.html` in a browser. The PDF links point to `../docs`, so keep the `docs` folder in the repository.

## Pages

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

Check the generated pages and links before you commit them. Update the site when the backend routes, models, or behavior change.

## GitHub Pages

The repository root contains this site under `backendmini/architecture-guide`. If GitHub Pages publishes from the repository root, use this path after you enable Pages:

`https://MadhuryaPasan.github.io/Facebook-Comment-Analyzer/backendmini/architecture-guide/`

The site is static. It does not need a build service.
