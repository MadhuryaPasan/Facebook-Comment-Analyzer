from __future__ import annotations

import html
import re
import shutil
from pathlib import Path

import documentation_pages as docs
import endpoint_maps


SITE = Path(__file__).resolve().parent
ROOT = SITE.parent
LEGACY = SITE / "index.html"
OLD = "\n".join(path.read_text(encoding="utf-8") for path in SITE.glob("*.html"))
REMOTE = "https://github.com/MadhuryaPasan/Facebook-Comment-Analyzer/blob/main/"


def find(pattern: str) -> str:
    match = re.search(pattern, OLD, re.S)
    if not match:
        raise ValueError(f"Could not find content in previous guide: {pattern}")
    return match.group(1)


def diagram(slug: str) -> str:
    svg = find(r'(<svg class="sequence-svg"[^>]*aria-labelledby="' + re.escape(slug) + r'-title.*?</svg>)')
    files = {
        "FastAPI app": "app/main.py", "health()": "app/main.py",
        "ready()": "app/main.py", "lifespan state": "app/main.py",
        "posts router": "app/modules/posts/router.py", "PostService": "app/modules/posts/service.py",
        "comments router": "app/modules/comments/router.py", "CommentService": "app/modules/comments/service.py",
        "reports router": "app/modules/report/router.py", "ReportService": "app/modules/report/service.py",
        "GraphClient": "libs/meta_graph_client/client.py", "CommentReport": "libs/comment_analyzer/report.py",
        "module router": "app/modules/*/router.py", "module service": "app/modules/*/service.py",
    }
    if slug == "report-class-flow":
        files["CommentService"] = "app/modules/comments/service.py"
    # Replace previous file labels when the site is rebuilt.
    svg = re.sub(r'<text\b[^>]*class="seq-actor-sub"[^>]*>.*?</text>', '', svg, flags=re.S)
    def add_file(match: re.Match) -> str:
        tag, x, name = match.group(1), match.group(2), match.group(3)
        path = files.get(html.unescape(name))
        if not path:
            return match.group(0)
        return tag.replace('y="46"', 'y="36"') + name + '</text>' + f'<text x="{x}" y="52" text-anchor="middle" class="seq-actor-sub">{html.escape(path)}</text>'
    svg = re.sub(r'(<text x="([^"]+)" y="(?:36|46)"[^>]*class="seq-actor-name"[^>]*>)([^<]*)</text>', add_file, svg)
    returned_models = {
        "get-posts": ("PostPageResponseDTO", "FBPostPage"),
        "get-page": ("PageResponseDTO", "FBPage"),
        "get-comments-page": ("CommentPageResponseDTO", "FBCommentPage"),
        "get-replies-page": ("CommentPageResponseDTO", "FBCommentPage"),
        "comment-threads": ("CommentListResponseDTO", "list[FBComment]"),
        "create-reply": ("MutationResponseDTO", "Meta result"),
        "delete-comment": ("MutationResponseDTO", "Meta result"),
        "new-endpoint-flow": ("_send_request(method, edge, params)", "HTTP request"),
    }
    if slug in returned_models:
        svg = svg.replace(*returned_models[slug])
    return svg


OVERVIEW = docs.overview()
CLASS_FLOW = diagram("report-class-flow")
NEW_ENDPOINT_FLOW = diagram("new-endpoint-flow")
ROUTE_GRAPHS = {key: diagram(key) for key in (
    "get-health", "get-ready", "get-posts", "get-page", "get-post",
    "get-comments-page", "comment-threads", "get-replies-page", "get-comment",
    "create-reply", "delete-comment", "comment-report",
)}
EXPLORE_JS = find(r'<script data-diagram-explore>(.*?)</script>')


def sequence(slug: str, title: str, description: str, actors: list[tuple[str, str]],
             messages: list[tuple[int, int, str, str]]) -> str:
    """Draw a sequence with file names under each participant."""
    width = 1280
    positions = [120 + i * 1040 / max(1, len(actors) - 1) for i in range(len(actors))]
    height = 100 + 48 * len(messages)
    parts = [f'<svg class="sequence-svg" viewBox="0 0 {width} {height}" xmlns="http://www.w3.org/2000/svg" role="img" aria-labelledby="{slug}-title {slug}-desc">',
             f'<title id="{slug}-title">{html.escape(title)}</title><desc id="{slug}-desc">{html.escape(description)}</desc>',
             f'<defs><marker id="{slug}-arrow" markerWidth="7" markerHeight="6" refX="7" refY="3" orient="auto"><polygon points="0 0,7 3,0 6" fill="context-stroke"/></marker></defs>']
    for x, (name, path) in zip(positions, actors):
        parts.append(f'<line x1="{x}" y1="66" x2="{x}" y2="{height-16}" class="seq-lifeline"/><rect x="{x-98}" y="18" width="196" height="48" rx="5" class="seq-actor"/><text x="{x}" y="36" text-anchor="middle" class="seq-actor-name">{html.escape(name)}</text><text x="{x}" y="52" text-anchor="middle" class="seq-actor-sub">{html.escape(path)}</text>')
    for i, (start, end, label, kind) in enumerate(messages):
        y = 110 + i * 48
        x1, x2 = positions[start], positions[end]
        path = f'M {x1} {y} h 24 v 18 h -24' if start == end else f'M {x1} {y} H {x2}'
        parts.append(f'<g class="seq-message {kind}"><path d="{path}" marker-end="url(#{slug}-arrow)"/><text x="{(x1+x2)/2}" y="{y-7}" text-anchor="middle" class="seq-message-label">{html.escape(label)}</text></g>')
    return ''.join(parts) + '</svg>'


STARTUP_FLOW = sequence("startup-flow", "Application startup", "Configuration and application setup before requests are handled.",
    [("Entry point", "main.py"), ("FastAPI app", "app/main.py"), ("Config", "app/core/config.py"), ("API router", "app/api/v1/router.py"), ("GraphClient", "libs/meta_graph_client/client.py")],
    [(0,1,"start application", "request"), (1,2,"read configuration", "request"), (2,1,"settings", "return"), (1,3,"include feature routers", "request"), (1,4,"lifespan creates client", "request"), (4,1,"client stored in app.state", "return"), (1,0,"application ready to serve", "success")])

PAGINATION_FLOW = sequence("pagination-flow", "GraphClient pagination", "One page returns a cursor. All pages mode follows the next link until exhausted or the total limit is reached.",
    [("PostService", "app/modules/posts/service.py"), ("GraphClient", "libs/meta_graph_client/client.py"), ("Page model", "libs/meta_graph_client/models.py"), ("Meta Graph API", "External service")],
    [(0,1,"get_all_posts(get_all=...)", "request"), (1,3,"request posts with limit", "request"), (3,1,"data and paging information", "return"), (1,2,"validate each FBPost", "request"), (2,1,"typed posts", "return"), (1,3,"follow next when get_all is true", "request"), (3,1,"next page, if available", "return"), (1,2,"create FBPostPage", "request"), (2,0,"page result", "success")])

MODEL_FLOW = sequence("model-flow", "Graph data and API models", "GraphClient validates Meta JSON into library models, and FastAPI applies the route response model.",
    [("Meta Graph API", "External service"), ("GraphClient", "libs/meta_graph_client/client.py"), ("FBPost / FBComment", "libs/meta_graph_client/models.py"), ("Feature service", "app/modules/*/service.py"), ("FastAPI route", "app/modules/*/router.py"), ("Response DTO", "app/modules/*/models/schemas.py")],
    [(0,1,"JSON response", "return"), (1,2,"_to_model() validates data", "request"), (2,1,"typed model", "return"), (1,3,"model result", "return"), (3,4,"service result", "return"), (4,5,"apply response model", "request"), (5,4,"serialized response", "return"), (4,4,"return JSON to caller", "success")])

CLASS_FLOW = sequence("report-class-flow", "Comment report processing", "ReportService loads flat comments and replies, then calls CommentReport to classify messages and build counts.",
    [("ReportService", "app/modules/report/service.py"), ("CommentService", "app/modules/comments/service.py"), ("GraphClient", "libs/meta_graph_client/client.py"), ("CommentReport", "libs/comment_analyzer/report.py"), ("Ollama", "External service")],
    [(0,1,"get_comment_threads_with_option(flat)", "request"), (1,2,"get_comments(include_replies=True)", "request"), (2,1,"FBComment records", "return"), (1,0,"flat list", "return"), (0,3,"create_report(comments)", "request"), (3,4,"system_one() for nonblank text", "request"), (4,3,"classification choices", "return"), (3,0,"CommentReportDTO", "return")])

ROUTE_GRAPHS["comment-report"] = sequence("comment-report", "Create a post comment report request flow", "The report router calls ReportService, which loads comments and calls CommentReport. See the comment report page for classification details.",
    [("API caller", "HTTP client"), ("reports router", "app/modules/report/router.py"), ("ReportService", "app/modules/report/service.py"), ("CommentService", "app/modules/comments/service.py"), ("GraphClient", "libs/meta_graph_client/client.py"), ("Meta Graph API", "External service")],
    [(0,1,"GET report for post", "request"), (1,2,"create_post_comment_report()", "request"), (2,3,"get_comment_threads_with_option(flat)", "request"), (3,4,"get_comments(include_replies=True)", "request"), (4,5,"fetch comment pages", "request"), (5,4,"comments and replies", "return"), (4,3,"FBComment records", "return"), (3,2,"flat list", "return"), (2,2,"CommentReport.create_report()", "request"), (2,1,"CommentReportDTO", "return"), (1,0,"CommentReportResponseDTO", "success")])


def e(value: str) -> str:
    return html.escape(value, quote=True)


def gh(path: str, label: str | None = None) -> str:
    repo_path = f"backendmini/{path}" if path.startswith(("app/", "libs/", "main.py", ".env.example")) else path
    return f'<a href="{REMOTE}{e(repo_path)}" target="_blank" rel="noreferrer">{e(label or path)}</a>'


def code(text: str, lang: str = "text") -> str:
    return f'<pre data-lang="{e(lang)}"><code>{e(text)}</code></pre>'


def table(headers: list[str], rows: list[list[str]]) -> str:
    head = "".join(f"<th scope=\"col\">{e(item)}</th>" for item in headers)
    body = "".join("<tr>" + "".join(f"<td>{cell}</td>" for cell in row) + "</tr>" for row in rows)
    return f'<div class="table-wrap"><table><thead><tr>{head}</tr></thead><tbody>{body}</tbody></table></div>'


PAGES = [
    ("index", "Overview", "index.html", "project fastapi meta graph api ollama stakeholders"),
    ("audiences", "For teams and stakeholders", "for-teams.html", "non-technical users limits report meanings"),
    ("setup", "Getting started", "getting-started.html", "python uv env token page id ollama run docs"),
    ("reading", "Documentation map", "documentation-map.html", "diataxis tutorial how-to reference explanation"),
    ("openapi", "OpenAPI guide", "openapi.html", "swagger redoc schema openapi json fastapi"),
    ("c4", "C4 diagrams", "c4.html", "architecture context container component diagrams"),
    ("api", "API reference", "api-reference.html", "routes endpoints posts comments replies report pagination"),
    ("architecture", "Architecture", "architecture.html", "folders files functions connections flow middleware"),
    ("graph-client", "Graph API client", "graph-client.html", "GraphClient fields models pagination errors"),
    ("report", "Comment report", "comment-report.html", "CommentReport TypeSafe Ollama DTO spam sentiment urgency issues"),
    ("developer", "Developer guide", "developer-guide.html", "new endpoint function router service dto pydantic models"),
    ("review", "Code review", "code-review.html", "cors duplicated request collection page dependency response model"),
    ("resources", "PDFs and publishing", "resources.html", "pdf preview github pages documentation standard"),
]


def shell(page_id: str, title: str, subtitle: str, content: str, section: str) -> str:
    groups = {
        "Start here": ("index", "audiences", "reading"),
        "Use the API": ("setup", "api", "openapi"),
        "Understand the code": ("architecture", "c4", "graph-client", "report"),
        "Build and maintain": ("developer", "review", "resources"),
    }
    nav = []
    names = {item[0]: item[1:] for item in PAGES}
    for group, ids in groups.items():
        nav.append(f'<p class="nav-group">{e(group)}</p>')
        for key in ids:
            label, href, keywords = names[key]
            current = ' aria-current="page"' if page_id == key else ""
            nav.append(f'<a class="nav-link" data-search="{e(label + " " + keywords)}" href="{e(href)}"{current}>{e(label)}</a>')
    return f'''<!doctype html>
<html lang="en" data-theme="light">
<head>
  <meta charset="utf-8">
  <meta name="viewport" content="width=device-width, initial-scale=1">
  <meta name="description" content="{e(subtitle)}">
  <title>{e(title)} · Meta Graph API Backend</title>
  <link rel="stylesheet" href="assets/site.css">
  <script src="assets/site.js" defer></script>
</head>
<body data-page="{e(page_id)}">
  <a class="skip-link" href="#doc-content">Skip to content</a>
  <div class="site-shell">
    <aside class="sidebar" id="sidebar">
      <a class="brand" href="index.html"><span class="brand-mark">MG</span><span><strong>Meta Graph API Backend</strong><small>Project docs</small></span></a>
      <div class="search-wrap">
        <label class="sr-only" for="docs-search">Search pages and routes</label>
        <input id="docs-search" type="search" placeholder="Search docs..." autocomplete="off" aria-controls="search-results">
        <kbd>Ctrl K</kbd>
        <div id="search-results" class="search-results" role="listbox" hidden></div>
      </div>
      <nav class="side-nav" id="side-nav" aria-label="Documentation">{''.join(nav)}</nav>
      <div class="sidebar-foot"><span>Graph API</span><span>v0.1.0</span></div>
    </aside>
    <button class="nav-scrim" id="nav-scrim" aria-label="Close navigation" hidden></button>
    <div class="content-shell">
      <header class="topbar">
        <button class="icon-button menu-button" id="menu-button" aria-label="Open navigation" aria-expanded="false"><span class="menu-glyph"></span></button>
        <div class="breadcrumbs"><a href="index.html">Docs</a><span>/</span><span>{e(section)}</span></div>
        <div class="top-actions">
          <a class="github-link" href="https://github.com/MadhuryaPasan/Facebook-Comment-Analyzer" target="_blank" rel="noreferrer" aria-label="Open project on GitHub">GitHub ↗</a>
          <label class="theme-control"><span class="sr-only">Color theme</span><select id="map-theme"><option value="light" selected>Light</option><option value="dark">Dark</option></select></label>
        </div>
      </header>
      <div class="doc-layout">
        <main class="doc-content" id="doc-content" tabindex="-1">
          <p class="eyebrow">{e(section)}</p>
          <h1>{e(title)}</h1>
          <p class="page-lead">{e(subtitle)}</p>
          {content}
        </main>
        <aside class="toc" aria-label="On this page"><p>On this page</p><nav id="page-toc"></nav></aside>
      </div>
    </div>
  </div>
</body>
</html>'''


CSS = r'''@import url('https://fonts.googleapis.com/css2?family=Geist:wght@400;500;600;700&family=Geist+Mono:wght@400;500;600&family=Instrument+Serif:ital@0;1&display=swap');
:root{color-scheme:light;--paper:#fff;--paper-soft:#f8f9fb;--paper-code:#f4f5f7;--ink:#20242b;--muted:#626b78;--soft:#7a8492;--rule:#e1e4e8;--rule-strong:#cbd1d9;--accent:#bf4520;--accent-wash:#fff4ef;--link:#2459a6;--good:#26734d;--font-sans:'Geist',system-ui,sans-serif;--font-serif:'Instrument Serif',Georgia,serif;--font-mono:'Geist Mono',ui-monospace,monospace;--sidebar:16.25rem;--topbar:3.5rem}
:root[data-theme=dark]{color-scheme:dark;--paper:#171a1f;--paper-soft:#1f232a;--paper-code:#111419;--ink:#edf0f4;--muted:#b2bbc6;--soft:#929ba7;--rule:#303640;--rule-strong:#414955;--accent:#f08a59;--accent-wash:#2a211e;--link:#8cb5f2;--good:#7ac59c}
*{box-sizing:border-box}html{scroll-behavior:smooth}body{margin:0;background:var(--paper);color:var(--ink);font:15px/1.65 var(--font-sans);-webkit-font-smoothing:antialiased}a{color:var(--link);text-decoration:none}a:hover{text-decoration:underline;text-underline-offset:3px}button,input,select{font:inherit;color:inherit}button{cursor:pointer}.sr-only{position:absolute;width:1px;height:1px;padding:0;margin:-1px;overflow:hidden;clip:rect(0,0,0,0);white-space:nowrap;border:0}.skip-link{position:fixed;top:-4rem;left:1rem;z-index:1000;background:var(--ink);color:var(--paper);padding:.6rem .9rem;border-radius:5px}.skip-link:focus{top:1rem}.site-shell{min-height:100vh}.sidebar{position:fixed;inset:0 auto 0 0;width:var(--sidebar);padding:1rem .9rem .75rem 1rem;border-right:1px solid var(--rule);background:var(--paper);display:flex;flex-direction:column;z-index:30}.brand{display:flex;align-items:center;gap:.7rem;color:var(--ink);padding:.3rem .35rem .95rem}.brand:hover{text-decoration:none}.brand-mark{width:2rem;height:2rem;border:1px solid var(--rule-strong);border-radius:6px;display:grid;place-items:center;font:600 .68rem var(--font-mono);letter-spacing:-.05em;background:var(--paper-soft)}.brand strong{display:block;font-size:.9rem;line-height:1.2}.brand small{display:block;color:var(--muted);font-size:.72rem;margin-top:.15rem}.search-wrap{position:relative;margin:.15rem .2rem 1rem}.search-wrap input{width:100%;height:2.35rem;border:1px solid var(--rule-strong);border-radius:6px;background:var(--paper);padding:.4rem 3.2rem .4rem .7rem;font-size:.78rem;outline:none}.search-wrap input:focus{border-color:var(--link);box-shadow:0 0 0 2px color-mix(in srgb,var(--link) 18%,transparent)}kbd{font: .65rem var(--font-mono);color:var(--soft);border:1px solid var(--rule);border-radius:4px;padding:.08rem .25rem}.search-wrap>kbd{position:absolute;right:.45rem;top:.58rem}.search-results{position:absolute;top:2.55rem;left:0;right:0;z-index:50;max-height:24rem;overflow:auto;background:var(--paper);border:1px solid var(--rule-strong);border-radius:7px;padding:.3rem;box-shadow:0 8px 28px rgba(20,25,33,.12)}.search-results a{display:block;padding:.45rem .55rem;border-radius:4px;color:var(--ink);font-size:.78rem}.search-results a:hover,.search-results a:focus{background:var(--paper-soft);text-decoration:none}.search-results small{display:block;color:var(--muted);font-size:.68rem}.side-nav{overflow:auto;flex:1;padding-right:.1rem}.nav-group{margin:1rem .45rem .35rem;color:var(--soft);font-size:.66rem;font-weight:600;letter-spacing:.08em;text-transform:uppercase}.nav-link{display:block;padding:.38rem .55rem;margin:.1rem 0;color:var(--muted);font-size:.8rem;border-radius:5px}.nav-link:hover{background:var(--paper-soft);color:var(--ink);text-decoration:none}.nav-link[aria-current=page]{background:var(--paper-soft);color:var(--ink);font-weight:600}.sidebar-foot{display:flex;justify-content:space-between;border-top:1px solid var(--rule);padding:.65rem .4rem .1rem;color:var(--soft);font: .65rem var(--font-mono)}.content-shell{margin-left:var(--sidebar);min-width:0}.topbar{height:var(--topbar);position:sticky;top:0;z-index:20;display:flex;align-items:center;justify-content:space-between;gap:1rem;padding:0 clamp(1.1rem,3vw,2.5rem);background:color-mix(in srgb,var(--paper) 92%,transparent);backdrop-filter:blur(12px);border-bottom:1px solid var(--rule)}.breadcrumbs{display:flex;align-items:center;gap:.55rem;color:var(--soft);font-size:.76rem;flex:1}.breadcrumbs a{color:var(--muted)}.top-actions{display:flex;align-items:center;gap:.8rem}.github-link{color:var(--muted);font-size:.75rem}.theme-control select{border:1px solid var(--rule);border-radius:5px;background:var(--paper);padding:.3rem .45rem;font-size:.72rem}.menu-button{display:none}.icon-button{border:1px solid var(--rule);background:var(--paper);border-radius:5px;width:2rem;height:2rem;place-items:center}.doc-layout{max-width:1440px;margin:0 auto;padding:3rem clamp(1.25rem,4.5vw,4.5rem) 5rem;display:grid;grid-template-columns:minmax(0,760px) 180px;gap:clamp(2rem,6vw,6rem);justify-content:center}.doc-content{min-width:0}.doc-content h1{font:400 clamp(2rem,3vw,2.65rem)/1.15 var(--font-serif);letter-spacing:-.02em;margin:.2rem 0 .65rem}.doc-content h2{font-size:1.35rem;line-height:1.3;letter-spacing:-.02em;margin:2.8rem 0 .65rem;padding-top:.2rem;scroll-margin-top:5rem}.doc-content h3{font-size:1rem;line-height:1.4;margin:1.7rem 0 .45rem;scroll-margin-top:5rem}.doc-content p{margin:.7rem 0}.page-lead{font-size:1.02rem;color:var(--muted);max-width:68ch;margin:0 0 2.1rem!important}.eyebrow{margin:0;color:var(--muted);font:600 .68rem/1.4 var(--font-mono);text-transform:uppercase;letter-spacing:.1em}.page-footer{margin-top:4rem;border-top:1px solid var(--rule);padding-top:1rem;color:var(--muted);font-size:.74rem}.page-footer p{display:inline;margin:0 1rem 0 0}.page-footer a{white-space:nowrap}.toc{position:sticky;top:calc(var(--topbar) + 2.5rem);align-self:start;max-height:calc(100vh - 6rem);overflow:auto;border-left:1px solid var(--rule);padding-left:.9rem}.toc>p{margin:0 0 .55rem;color:var(--muted);font-size:.7rem;font-weight:600}.toc nav a{display:block;padding:.2rem 0 .2rem .45rem;margin-left:-.95rem;border-left:1px solid transparent;color:var(--soft);font-size:.68rem;line-height:1.45}.toc nav a:hover,.toc nav a.is-active{color:var(--ink);text-decoration:none;border-left-color:var(--accent)}.toc nav a.level-3{padding-left:.9rem}.note,.warning,.success-note{border:1px solid var(--rule);border-left:3px solid var(--link);border-radius:5px;background:var(--paper-soft);padding:.8rem 1rem;margin:1rem 0}.warning{border-left-color:var(--accent);background:var(--accent-wash)}.success-note{border-left-color:var(--good)}.note p,.warning p,.success-note p{margin:.2rem 0}.note-title{font-weight:600;font-size:.83rem}.card-grid{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.8rem;margin:1rem 0}.card{border:1px solid var(--rule);border-radius:6px;padding:.9rem 1rem;background:var(--paper)}.card h3{margin:.1rem 0 .35rem}.card p{margin:.25rem 0;color:var(--muted);font-size:.86rem}.card-link{display:block;color:var(--ink)}.card-link:hover{border-color:var(--rule-strong);text-decoration:none}.card-link strong{display:block}.card-link span{color:var(--muted);font-size:.83rem}.pill-row{display:flex;flex-wrap:wrap;gap:.4rem;margin:.8rem 0}.pill{display:inline-flex;border:1px solid var(--rule);border-radius:4px;padding:.15rem .45rem;color:var(--muted);font-size:.7rem}.table-wrap{width:100%;overflow-x:auto;margin:1rem 0}table{width:100%;border-collapse:collapse;font-size:.8rem;line-height:1.5}th,td{padding:.55rem .65rem;text-align:left;vertical-align:top;border:1px solid var(--rule)}th{font-size:.72rem;font-weight:600;color:var(--muted);background:var(--paper-soft)}td:first-child{font-family:var(--font-mono);font-size:.75rem}pre{position:relative;overflow:auto;margin:1rem 0;padding:1rem 1.1rem;background:#171a1f;color:#e7ebf1;border:1px solid #303640;border-radius:6px;font: .78rem/1.65 var(--font-mono);tab-size:4}pre code{font:inherit;white-space:pre}.copy-button{position:absolute;right:.45rem;top:.45rem;border:1px solid #515a66;background:#222832;color:#d1d7df;border-radius:4px;padding:.2rem .45rem;font:.65rem var(--font-sans)}.copy-button:hover{background:#303743}.inline-code,.doc-content code:not(pre code){font: .85em var(--font-mono);background:var(--paper-soft);border:1px solid var(--rule);border-radius:3px;padding:.07rem .23rem;overflow-wrap:anywhere}.doc-content pre code{background:none;border:0;padding:0}.tree{font-size:.75rem}.tree code{background:none!important;border:0!important;padding:0!important}.steps{padding-left:1.25rem}.steps li{padding-left:.2rem;margin:.55rem 0}.steps li::marker{color:var(--accent);font-family:var(--font-mono);font-weight:600}.route-jump{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.35rem .8rem;margin:1rem 0 2rem}.route-jump a{font-size:.75rem;border-bottom:1px solid var(--rule);padding:.42rem .1rem}.route-jump code{display:block;color:var(--muted);font-size:.68rem}.api-entry{border-top:1px solid var(--rule);padding:1.6rem 0 2rem;scroll-margin-top:5rem}.api-entry h2{margin:.2rem 0 .5rem;padding:0;font-size:1.25rem}.api-entry h3{margin-top:1.2rem}.api-entry .route-path{font: .78rem/1.55 var(--font-mono);overflow-wrap:anywhere;color:var(--muted)}.method{display:inline-block;font:600 .68rem var(--font-mono);letter-spacing:.04em;border:1px solid var(--rule-strong);border-radius:4px;padding:.18rem .4rem;margin-right:.4rem}.method.get{color:var(--link)}.method.post{color:var(--good)}.method.delete{color:var(--accent)}.svg-scroller,.sequence-wrap{width:100%;overflow-x:auto;border:1px solid var(--rule);border-radius:6px;background:var(--paper);margin:1rem 0}.svg-scroller svg{display:block;min-width:1280px;width:100%}.sequence-wrap svg{display:block;width:100%;min-width:1280px}.seq-lifeline{stroke:var(--rule-strong);stroke-width:1;stroke-dasharray:4 4}.seq-actor{fill:var(--paper);stroke:var(--muted);stroke-width:1.2}.seq-actor-name{fill:var(--ink);font:600 12px var(--font-sans)}.seq-actor-sub{fill:var(--muted);font:9px var(--font-mono)}.seq-message path{fill:none;stroke-width:1.6}.seq-message.request path{stroke:var(--link)}.seq-message.return path{stroke:var(--muted);stroke-dasharray:5 4}.seq-message.success path{stroke:var(--accent);stroke-width:2}.seq-message-label{fill:var(--ink);font:8px var(--font-mono);paint-order:stroke;stroke:var(--paper);stroke-width:5px;stroke-linejoin:round}.endpoint-notes{display:grid;grid-template-columns:1.3fr 1fr;gap:1.25rem}.endpoint-notes h3{margin:.3rem 0}.endpoint-notes p,.endpoint-notes li{font-size:.82rem}.endpoint-notes ul{padding-left:1.2rem}.endpoint-notes li{margin:.22rem 0}.source-links{display:flex;flex-wrap:wrap;gap:.3rem .65rem;font-size:.74rem}.source-links a{overflow-wrap:anywhere}.endpoint-facts{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.7rem}.endpoint-facts .card{margin:0}.pdf-preview{border:1px solid var(--rule);border-radius:6px;background:var(--paper-soft);margin:.8rem 0 1.8rem;overflow:hidden}.pdf-preview summary{cursor:pointer;padding:.75rem 1rem;font-size:.84rem;font-weight:600}.pdf-preview iframe{display:block;width:100%;height:min(78vh,850px);border:0;border-top:1px solid var(--rule);background:#e8ebef}.folder-tree{white-space:pre;overflow:auto}.status-dot{display:inline-block;width:.46rem;height:.46rem;border-radius:50%;background:var(--good);margin-right:.3rem}.route-filter{width:100%;max-width:24rem;border:1px solid var(--rule-strong);border-radius:5px;padding:.5rem .65rem;background:var(--paper);font-size:.8rem}.empty-search{color:var(--muted);font-size:.75rem;padding:.5rem}.nav-scrim{display:none}
/* Interactive architecture map */
.map{border:1px solid var(--rule);border-radius:6px;background:var(--paper-soft);padding:.75rem;margin:1rem 0}
.map .controls{display:flex;justify-content:space-between;align-items:center;gap:.8rem;flex-wrap:wrap;border-bottom:1px solid var(--rule);padding:.15rem .25rem .7rem}
.map fieldset{display:flex;gap:.7rem 1rem;flex-wrap:wrap;border:0;padding:0;margin:0}
.map legend{position:absolute;width:1px;height:1px;overflow:hidden;clip:rect(0,0,0,0)}
.map label,.map button{font-size:.72rem;color:var(--muted)}
.map button{border:1px solid var(--rule-strong);background:var(--paper);border-radius:4px;padding:.28rem .5rem}
.diagram-container{overflow-x:auto}.diagram-container svg{display:block;min-width:1000px;width:100%;height:auto}
.node-box{fill:var(--paper);stroke:var(--rule-strong);stroke-width:1.4}.name{fill:var(--ink);font:600 13px var(--font-sans)}.purpose{fill:var(--muted);font:10px var(--font-mono)}
.edge-label{fill:var(--muted);font:9px var(--font-mono);paint-order:stroke;stroke:var(--paper-soft);stroke-width:5px;stroke-linejoin:round}
g[data-kind] path{stroke:var(--muted);stroke-width:1.5;fill:none}g[data-kind=http] path{stroke:var(--link)}g[data-kind=graph] path{stroke:var(--good)}g[data-kind=model] path{stroke:var(--accent)}
g[data-node]{cursor:pointer;outline:none}g[data-node]:focus .node-box,g[data-node]:hover .node-box{stroke:var(--accent);stroke-width:2.2}g[data-node][aria-pressed=true] .node-box{stroke:var(--accent);stroke-width:2.5}
.is-dimmed{opacity:.16}.is-filtered{opacity:0;pointer-events:none}.instructions,.overview-caption,[data-status]{font-size:.73rem;color:var(--muted)}.instructions{margin:.2rem .25rem .55rem!important}.overview-caption{margin:.5rem .25rem .15rem!important}.component-details{display:grid;grid-template-columns:repeat(2,minmax(0,1fr));gap:.55rem;margin:.8rem 0}.component-details>div{border:1px solid var(--rule);border-radius:5px;padding:.55rem .7rem}.component-details dt{font-size:.78rem;font-weight:600}.component-details dd{margin:.15rem 0 0;color:var(--muted);font-size:.74rem;line-height:1.5}.component-details [data-detail].is-selected{border-color:var(--accent);background:var(--accent-wash)}
@media(max-width:1050px){.doc-layout{grid-template-columns:minmax(0,760px);justify-content:start}.toc{display:none}}
@media(max-width:760px){:root{--sidebar:17rem}.sidebar{transform:translateX(-105%);transition:transform .18s ease;box-shadow:none}.sidebar.is-open{transform:translateX(0);box-shadow:8px 0 24px rgba(0,0,0,.12)}.content-shell{margin-left:0}.menu-button{display:grid}.topbar{padding:0 .85rem;gap:.55rem}.breadcrumbs{font-size:.68rem}.github-link{display:none}.doc-layout{padding:2rem 1.1rem 4rem}.doc-content h1{font-size:2rem}.card-grid,.endpoint-notes,.endpoint-facts,.route-jump,.component-details{grid-template-columns:1fr}.nav-scrim:not([hidden]){display:block;position:fixed;inset:0;background:rgba(10,15,25,.35);border:0;z-index:25}.page-footer p{display:block;margin-bottom:.45rem}}
@media print{.sidebar,.topbar,.toc,.nav-scrim,.copy-button,.guide-nav,.route-filter{display:none!important}.content-shell{margin:0}.doc-layout{display:block;max-width:none;padding:0}.doc-content{max-width:none}.svg-scroller,.sequence-wrap{overflow:visible}.svg-scroller svg,.sequence-wrap svg{min-width:0}a{color:inherit;text-decoration:underline}}
'''

CSS_OVERRIDES = r'''


body[data-page=architecture] .doc-layout{grid-template-columns:minmax(0,1080px) 160px;gap:2rem}
@media(max-width:1200px){body[data-page=architecture] .doc-layout{grid-template-columns:minmax(0,1fr)}body[data-page=architecture] .toc{display:none}}
.diagram-container .overview-svg{display:block;width:100%;min-width:900px;height:auto}
.overview-svg .purpose{font-size:11px}
.overview-svg .name{font-size:16px}
.overview-svg .edge-label{font-size:12px;stroke-width:5px}
.diagram-container{overflow-x:auto}
.seq-message-label{font-size:12px}
.seq-actor-sub{font-size:10px}
.c4-figure{margin:1rem 0;padding:1rem;border:1px solid var(--rule);border-radius:6px}
.c4-figure figcaption{font-weight:600;margin-bottom:.8rem}
.c4-row{display:flex;align-items:stretch;gap:.4rem;flex-wrap:wrap}
.c4-box{flex:1 1 125px;border:1px solid var(--rule-strong);border-radius:5px;padding:.7rem;background:var(--paper-soft);overflow-wrap:anywhere}
.c4-box strong,.c4-box small{display:block}.c4-box small{color:var(--muted);font-size:.75rem}
.c4-link{display:flex;flex-direction:column;align-items:center;justify-content:center;font-size:.68rem;color:var(--muted)}
.c4-link b{font-size:1.2rem;color:var(--link);line-height:1}
.diagram-note{font-size:.75rem;color:var(--muted)}
.error-flow{display:block;width:100%;height:auto;border:1px solid var(--rule);border-radius:6px;background:var(--paper-soft);margin:1rem 0}
'''


JS = r'''(() => {
  const root = document.documentElement;
  const theme = document.getElementById('map-theme');
  const savedTheme = localStorage.getItem('backendmini-docs-theme');
  const applyTheme = value => { root.dataset.theme = value; if (theme) theme.value = value; localStorage.setItem('backendmini-docs-theme', value); };
  applyTheme(savedTheme === 'dark' ? 'dark' : 'light');
  theme?.addEventListener('change', () => applyTheme(theme.value));

  const sidebar = document.getElementById('sidebar');
  const menu = document.getElementById('menu-button');
  const scrim = document.getElementById('nav-scrim');
  const closeMenu = () => { sidebar?.classList.remove('is-open'); scrim.hidden = true; menu?.setAttribute('aria-expanded','false'); };
  menu?.addEventListener('click', () => { const open = !sidebar.classList.contains('is-open'); sidebar.classList.toggle('is-open',open); scrim.hidden = !open; menu.setAttribute('aria-expanded',String(open)); });
  scrim?.addEventListener('click',closeMenu);

  document.querySelectorAll('pre').forEach(pre => {
    if (!pre.querySelector('code')) return;
    const button = document.createElement('button');
    button.type='button'; button.className='copy-button'; button.textContent='Copy';
    button.addEventListener('click',async()=>{try{await navigator.clipboard.writeText(pre.querySelector('code').innerText);button.textContent='Copied';setTimeout(()=>button.textContent='Copy',1200)}catch{button.textContent='Select code';setTimeout(()=>button.textContent='Copy',1200)}});
    pre.append(button);
  });

  const content = document.getElementById('doc-content');
  const toc = document.getElementById('page-toc');
  if (content && toc) {
    const headings = [...content.querySelectorAll('h2,h3')];
    for (const [index, heading] of headings.entries()) {
      if (!heading.id) heading.id = heading.textContent.toLowerCase().trim().replace(/[^a-z0-9]+/g,'-').replace(/^-|-$/g,'') + '-' + index;
      const link = document.createElement('a'); link.href='#'+heading.id; link.textContent=heading.textContent; link.className=heading.tagName.toLowerCase()==='h3'?'level-3':''; toc.append(link);
    }
    if ('IntersectionObserver' in window) {
      const links = [...toc.querySelectorAll('a')];
      const observer = new IntersectionObserver(entries => { for (const entry of entries) if (entry.isIntersecting) { links.forEach(a=>a.classList.toggle('is-active',a.hash==='#'+entry.target.id)); } },{rootMargin:'-8% 0px -78% 0px'});
      headings.forEach(h=>observer.observe(h));
    }
  }

  const docs = [
    {title:'Documentation map',url:'documentation-map.html',text:'Diataxis tutorials how-to reference explanation'},
    {title:'C4 diagrams',url:'c4.html',text:'System context container component architecture'},
    {title:'OpenAPI guide',url:'openapi.html',text:'Swagger ReDoc schema FastAPI JSON'},
    {title:'Overview',url:'index.html',text:'Project scope FastAPI Meta Graph API Ollama no database audiences'},
    {title:'For teams and stakeholders',url:'for-teams.html',text:'Non-technical summary report meaning limits data flow'},
    {title:'Getting started',url:'getting-started.html',text:'Python uv environment access token Page ID Graph Explorer install Ollama run API docs'},
    {title:'API reference',url:'api-reference.html',text:'All routes request examples pagination DTO responses and errors posts comments replies report'},
    {title:'Architecture',url:'architecture.html',text:'Folder structure file connections function flow middleware startup'},
    {title:'Graph API client',url:'graph-client.html',text:'GraphClient fields methods request pagination paging.next after errors models'},
    {title:'Comment report',url:'comment-report.html',text:'CommentReport TypeSafeClient system_one Ollama issues sentiment urgency spam no_message'},
    {title:'Developer guide',url:'developer-guide.html',text:'Add endpoint router service DTO schema Pydantic GraphClient errors'},
    {title:'Code review',url:'code-review.html',text:'CORS duplicate helper exception dependency response_model'},
    {title:'PDFs and publishing',url:'resources.html',text:'PDF preview Meta setup API guide GitHub Pages'},
    {title:'GET /api/v1/posts',url:'api-reference.html#get-posts',text:'Posts pagination_size after get_all max_results since until'},
    {title:'GET /api/v1/posts/page',url:'api-reference.html#get-page',text:'Page information FBPage'},
    {title:'GET /api/v1/posts/{post_id}',url:'api-reference.html#get-post',text:'Single post FBPost'},
    {title:'GET /api/v1/posts/{post_id}/comments/page',url:'api-reference.html#get-comments-page',text:'Comments pagination since until order after get_all max_results'},
    {title:'GET /api/v1/posts/{post_id}/comment-threads',url:'api-reference.html#comment-threads',text:'include_replies none flat nested max_threads'},
    {title:'GET /api/v1/comments/{comment_id}/replies/page',url:'api-reference.html#get-replies-page',text:'Replies pagination since until order after get_all max_results'},
    {title:'GET /api/v1/comments/{comment_id}',url:'api-reference.html#get-comment',text:'Single comment FBComment'},
    {title:'POST /api/v1/comments/{comment_id}/replies',url:'api-reference.html#create-reply',text:'Create reply message body 201'},
    {title:'DELETE /api/v1/comments/{comment_id}',url:'api-reference.html#delete-comment',text:'Delete comment reply'},
    {title:'GET /api/v1/reports/posts/{post_id}/commentreport',url:'api-reference.html#comment-report',text:'Report classify comments Ollama decision model'},
    {title:'GraphClient.get_all_posts',url:'graph-client.html#pagination',text:'get_all after cursor max_results pagination_size'},
    {title:'CommentReport.create_report',url:'comment-report.html#classification',text:'classify comments counts IDs no_message spam'}
  ];
  const search = document.getElementById('docs-search');
  const results = document.getElementById('search-results');
  const renderResults = () => {
    if (!search || !results) return;
    const q = search.value.trim().toLowerCase();
    if (!q) { results.hidden=true; results.replaceChildren(); return; }
    const matches=docs.filter(item=>(item.title+' '+item.text).toLowerCase().includes(q)).slice(0,9);
    results.replaceChildren();
    if (!matches.length) { const p=document.createElement('p');p.className='empty-search';p.textContent='No matching page or route.';results.append(p); }
    for (const item of matches) { const a=document.createElement('a');a.href=item.url;a.setAttribute('role','option');a.innerHTML=`${item.title}<small>${item.text.split(' ').slice(0,8).join(' ')}</small>`;results.append(a); }
    results.hidden=false;
  };
  search?.addEventListener('input',renderResults);
  search?.addEventListener('keydown',event=>{if(event.key==='Enter'){const first=results?.querySelector('a');if(first)location.href=first.href;}if(event.key==='Escape'){results.hidden=true;search.blur();}});
  document.addEventListener('keydown',event=>{if((event.ctrlKey||event.metaKey)&&event.key.toLowerCase()==='k'){event.preventDefault();search?.focus();search?.select();}});
  document.addEventListener('click',event=>{if(!event.target.closest('.search-wrap')&&results)results.hidden=true;});

  const routeFilter=document.getElementById('route-filter');
  routeFilter?.addEventListener('input',()=>{const q=routeFilter.value.toLowerCase();let visible=0;document.querySelectorAll('.api-entry').forEach(entry=>{const show=entry.dataset.search.toLowerCase().includes(q);entry.hidden=!show;if(show)visible++;});const empty=document.getElementById('route-empty');if(empty)empty.hidden=visible>0;});

})();
'''


def source_links(paths: list[str]) -> str:
    return '<p class="source-links">Source: ' + " · ".join(gh(path) for path in paths) + "</p>"


def list_html(items: list[str], ordered: bool = False) -> str:
    tag = "ol" if ordered else "ul"
    return f"<{tag}>" + "".join(f"<li>{item}</li>" for item in items) + f"</{tag}>"


API_ROUTES = [
    {
        "id":"health", "method":"GET", "path":"/health", "title":"Health check",
        "description":"Checks that the FastAPI process is running. This route does not call Meta.",
        "graph":"get-health", "response":"A small JSON object: { \"status\": \"ok\" }.",
        "params":[], "examples":[("Check process health", "GET /health")],
        "notes":["The route is defined in app/main.py.", "No GraphClient dependency is used."],
        "files":["backendmini/app/main.py"],
    },
    {
        "id":"ready", "method":"GET", "path":"/ready", "title":"Readiness check",
        "description":"Checks that the app has a configured Meta GraphClient.",
        "graph":"get-ready", "response":"Returns { \"status\": \"ready\" } when the client is ready.",
        "params":[], "examples":[("Check Meta client readiness", "GET /ready")],
        "notes":["If Page credentials are missing, the route returns 503 META_NOT_CONFIGURED.", "If startup stored a GraphClient error, this route raises it through the shared handler."],
        "files":["backendmini/app/main.py", "backendmini/app/core/exception_handlers.py"],
    },
    {
        "id":"get-posts", "method":"GET", "path":"/api/v1/posts", "title":"Get Page posts",
        "description":"Gets one Meta page of posts by default. Set get_all=true to follow Meta paging.next links.",
        "graph":"get-posts", "response":"PostPageResponseDTO. It contains data, count, has_more, and next_cursor.",
        "params":[
            ["since", "Date or omit", "Include posts created on or after this UTC date. Format: YYYY-MM-DD."],
            ["until", "Date or omit", "Include posts created on or before this UTC date. A date-only value includes the full UTC day."],
            ["pagination_size", "1 to 100; default 25", "Number of posts requested per Meta page. It is not the total result limit."],
            ["after", "Cursor or omit", "Pass next_cursor from the previous response to load the next page."],
            ["get_all", "true or false; default false", "Follow Meta's next links when true. after is ignored in this mode."],
            ["max_results", "1 to 10,000 or omit", "Optional total cap. Use only with get_all=true. Zero is invalid."],
        ],
        "examples":[
            ("Get one page of 25 posts", "GET /api/v1/posts?pagination_size=25"),
            ("Load the next page", "GET /api/v1/posts?pagination_size=25&after={next_cursor}"),
            ("Get all posts", "GET /api/v1/posts?get_all=true&pagination_size=25"),
            ("Get all posts with a total cap", "GET /api/v1/posts?get_all=true&pagination_size=25&max_results=500"),
            ("Get posts in a date range", "GET /api/v1/posts?since=2026-12-01&until=2026-12-11&get_all=true&max_results=500"),
            ("Get one UTC day", "GET /api/v1/posts?since=2026-12-11&until=2026-12-11&get_all=true"),
        ],
        "notes":["When get_all=true, pagination_size still controls each Meta request. It does not set the total count.", "When max_results is omitted, the client follows pages until Meta has no next link.", "Use the same filters with after. A cursor belongs to the query that returned it."],
        "files":["backendmini/app/modules/posts/router.py", "backendmini/app/modules/posts/service.py", "backendmini/app/modules/posts/models/schemas.py", "backendmini/libs/meta_graph_client/client.py", "backendmini/libs/meta_graph_client/models.py"],
    },
    {
        "id":"get-page", "method":"GET", "path":"/api/v1/posts/page", "title":"Get Page information",
        "description":"Gets public information for the Page configured in .env.",
        "graph":"get-page", "response":"PageResponseDTO, based on FBPage.",
        "params":[], "examples":[("Get the configured Page", "GET /api/v1/posts/page")],
        "notes":["GraphClient calls get_page_info() with PAGE_FIELDS and REQUIRED_PAGE_FIELDS."],
        "files":["backendmini/app/modules/posts/router.py", "backendmini/app/modules/posts/service.py", "backendmini/app/modules/posts/models/schemas.py", "backendmini/libs/meta_graph_client/client.py", "backendmini/libs/meta_graph_client/models.py"],
    },
    {
        "id":"get-post", "method":"GET", "path":"/api/v1/posts/{post_id}", "title":"Get one post",
        "description":"Gets one post by its Meta ID.",
        "graph":"get-post", "response":"Returns an FBPost object. The route has no explicit response_model declaration.",
        "params":[["post_id", "Path; non-empty", "Full Meta post ID. Use the ID returned by the posts endpoint."]],
        "examples":[("Get one post", "GET /api/v1/posts/POST_ID")],
        "notes":["The route calls PostService.get_post(), then GraphClient.get_post_details()."],
        "files":["backendmini/app/modules/posts/router.py", "backendmini/app/modules/posts/service.py", "backendmini/libs/meta_graph_client/client.py", "backendmini/libs/meta_graph_client/models.py"],
    },
    {
        "id":"get-comments-page", "method":"GET", "path":"/api/v1/posts/{post_id}/comments/page", "title":"Get post comments",
        "description":"Gets top-level comments for a post. It does not include replies.",
        "graph":"get-comments-page", "response":"CommentPageResponseDTO. It contains data, count, has_more, and next_cursor.",
        "params":[
            ["post_id", "Path; non-empty", "Meta post ID."],
            ["since", "Date or omit", "Include comments on or after this UTC date. Format: YYYY-MM-DD."],
            ["until", "Date or omit", "Include comments on or before this UTC date. A date-only value includes the full UTC day."],
            ["order", "chronological or reverse_chronological; default chronological", "Order comments by creation time."],
            ["pagination_size", "1 to 100; default 100", "Number of comments requested per Meta page."],
            ["after", "Cursor or omit", "Pass next_cursor from the previous response to load the next page."],
            ["get_all", "true or false; default false", "Follow Meta's next links when true. after is ignored in this mode."],
            ["max_results", "1 to 10,000 or omit", "Optional total cap. Use only with get_all=true. Zero is invalid."],
        ],
        "examples":[
            ("Get one page", "GET /api/v1/posts/POST_ID/comments/page?pagination_size=25"),
            ("Load the next page", "GET /api/v1/posts/POST_ID/comments/page?pagination_size=25&after={next_cursor}"),
            ("Get all comments", "GET /api/v1/posts/POST_ID/comments/page?get_all=true&pagination_size=25"),
            ("Get all comments with a total cap", "GET /api/v1/posts/POST_ID/comments/page?get_all=true&max_results=500"),
            ("Get one UTC day", "GET /api/v1/posts/POST_ID/comments/page?since=2026-12-11&until=2026-12-11&get_all=true"),
        ],
        "notes":["The route passes include_replies=False. Meta receives filter=toplevel.", "With get_all=true, after is ignored. pagination_size still sets each Meta request."],
        "files":["backendmini/app/modules/comments/router.py", "backendmini/app/modules/comments/service.py", "backendmini/app/modules/comments/models/schemas.py", "backendmini/libs/meta_graph_client/client.py", "backendmini/libs/meta_graph_client/models.py"],
    },
    {
        "id":"comment-threads", "method":"GET", "path":"/api/v1/posts/{post_id}/comment-threads", "title":"Get comment threads",
        "description":"Gets comments with no replies, flat replies, or nested replies.",
        "graph":"comment-threads", "response":"CommentListResponseDTO with data: list[FBComment] and count.",
        "params":[
            ["post_id", "Path; non-empty", "Meta post ID."],
            ["include_replies", "none, flat, nested; default nested", "none returns top-level comments. flat puts comments and replies in one list. nested puts replies under each comment."],
            ["max_threads", "1 to 1,000 or omit", "Maximum number of top-level comments. Replies do not count toward this value."],
            ["order", "chronological or reverse_chronological; default chronological", "Order comments and replies."],
            ["pagination_size", "1 to 1,000 or omit", "Number of items per Meta request. Omit it to use FB_PAGINATION_SIZE."],
        ],
        "examples":[
            ("Get top-level comments only", "GET /api/v1/posts/POST_ID/comment-threads?include_replies=none"),
            ("Get a flat list", "GET /api/v1/posts/POST_ID/comment-threads?include_replies=flat"),
            ("Get nested replies for up to 10 comments", "GET /api/v1/posts/POST_ID/comment-threads?include_replies=nested&max_threads=10"),
            ("Use a Meta page size of 250", "GET /api/v1/posts/POST_ID/comment-threads?include_replies=nested&pagination_size=250"),
        ],
        "notes":["This route has no after or get_all parameter. GraphClient follows Meta pages.", "Omit max_threads to get all matching top-level comments. Nested mode can make a request for each comment that has replies.", "max_threads currently has no effect in flat mode."],
        "files":["backendmini/app/modules/comments/router.py", "backendmini/app/modules/comments/service.py", "backendmini/app/modules/comments/models/schemas.py", "backendmini/libs/meta_graph_client/client.py", "backendmini/libs/meta_graph_client/models.py"],
    },
    {
        "id":"get-replies-page", "method":"GET", "path":"/api/v1/comments/{comment_id}/replies/page", "title":"Get replies to a comment",
        "description":"Gets one page of replies to a comment. It does not recursively load replies to those replies.",
        "graph":"get-replies-page", "response":"CommentPageResponseDTO. It contains data, count, has_more, and next_cursor.",
        "params":[
            ["comment_id", "Path; non-empty", "Meta ID of the parent comment."],
            ["since", "Date or omit", "Include replies on or after this UTC date. Format: YYYY-MM-DD."],
            ["until", "Date or omit", "Include replies on or before this UTC date. A date-only value includes the full UTC day."],
            ["order", "chronological or reverse_chronological; default chronological", "Order replies by creation time."],
            ["pagination_size", "1 to 100; default 100", "Number of replies requested per Meta page."],
            ["after", "Cursor or omit", "Pass next_cursor from the previous response to load the next page."],
            ["get_all", "true or false; default false", "Follow Meta's next links when true. after is ignored in this mode."],
            ["max_results", "1 to 10,000 or omit", "Optional total cap. Use only with get_all=true. Zero is invalid."],
        ],
        "examples":[
            ("Get one page", "GET /api/v1/comments/COMMENT_ID/replies/page?pagination_size=25"),
            ("Load the next page", "GET /api/v1/comments/COMMENT_ID/replies/page?pagination_size=25&after={next_cursor}"),
            ("Get all replies", "GET /api/v1/comments/COMMENT_ID/replies/page?get_all=true&pagination_size=25"),
            ("Get all replies with a total cap", "GET /api/v1/comments/COMMENT_ID/replies/page?get_all=true&max_results=500"),
        ],
        "notes":["With get_all=true, after is ignored. pagination_size still sets each Meta request.", "The endpoint does not expose include_nested_replies."],
        "files":["backendmini/app/modules/comments/router.py", "backendmini/app/modules/comments/service.py", "backendmini/app/modules/comments/models/schemas.py", "backendmini/libs/meta_graph_client/client.py", "backendmini/libs/meta_graph_client/models.py"],
    },
    {
        "id":"get-comment", "method":"GET", "path":"/api/v1/comments/{comment_id}", "title":"Get one comment",
        "description":"Gets one comment or reply by its Meta ID.",
        "graph":"get-comment", "response":"Returns an FBComment object. The route has no explicit response_model declaration.",
        "params":[["comment_id", "Path; non-empty", "Full Meta comment or reply ID."]],
        "examples":[("Get one comment", "GET /api/v1/comments/COMMENT_ID")],
        "notes":["The client maps the response to FBComment. The model supports author, parent, attachment, reactions, and replies."],
        "files":["backendmini/app/modules/comments/router.py", "backendmini/app/modules/comments/service.py", "backendmini/libs/meta_graph_client/client.py", "backendmini/libs/meta_graph_client/models.py"],
    },
    {
        "id":"create-reply", "method":"POST", "path":"/api/v1/comments/{comment_id}/replies", "title":"Create a reply",
        "description":"Creates a Page reply to an existing comment.",
        "graph":"create-reply", "response":"HTTP 201. MutationResponseDTO contains success and the new comment id.",
        "params":[["comment_id", "Path; non-empty", "Meta ID of the comment to reply to."]],
        "body":[["message", "JSON string; 1 to 8,000 characters", "Text for the Page reply. The request model is ReplyRequestDTO."]],
        "examples":[("Create a reply", "POST /api/v1/comments/COMMENT_ID/replies\nContent-Type: application/json\n\n{\n  \"message\": \"Thanks for your feedback.\"\n}"), ("Example response", "{\n  \"success\": true,\n  \"id\": \"NEW_COMMENT_ID\"\n}")],
        "notes":["ReplyRequestDTO accepts a message from 1 to 8,000 characters.", "The Page token must have permission to reply to the selected comment."],
        "files":["backendmini/app/modules/comments/router.py", "backendmini/app/modules/comments/service.py", "backendmini/app/shared/schemas.py", "backendmini/libs/meta_graph_client/client.py"],
    },
    {
        "id":"delete-comment", "method":"DELETE", "path":"/api/v1/comments/{comment_id}", "title":"Delete a comment or reply",
        "description":"Deletes a comment or reply that the configured Page token can manage.",
        "graph":"delete-comment", "response":"MutationResponseDTO contains success.",
        "params":[["comment_id", "Path; non-empty", "Meta ID of the comment or reply to delete."]],
        "examples":[("Delete a comment", "DELETE /api/v1/comments/COMMENT_ID"), ("Example response", "{\n  \"success\": true\n}")],
        "notes":["The Page token must have permission to manage the selected comment.", "This route returns the Meta success result through MutationResponseDTO."],
        "files":["backendmini/app/modules/comments/router.py", "backendmini/app/modules/comments/service.py", "backendmini/app/shared/schemas.py", "backendmini/libs/meta_graph_client/client.py"],
    },
    {
        "id":"comment-report", "method":"GET", "path":"/api/v1/reports/posts/{post_id}/commentreport", "title":"Create a comment report",
        "description":"Loads comments and replies for one post, then classifies their text with the configured decision model.",
        "graph":"comment-report", "response":"CommentReportResponseDTO wraps the report in data.",
        "params":[["post_id", "Path; non-empty", "Meta post ID. This is the only request input."]],
        "examples":[("Create a report", "GET /api/v1/reports/posts/POST_ID/commentreport")],
        "notes":["The report service requests a flat list of comments and replies and follows Meta pagination.", "The route has no date, order, after, or pagination_size parameter.", "The current total_customer_threads field counts each returned comment and reply record."],
        "files":["backendmini/app/modules/report/router.py", "backendmini/app/modules/report/service.py", "backendmini/app/modules/report/models/schemas.py", "backendmini/libs/comment_analyzer/report.py", "backendmini/libs/comment_analyzer/models.py"],
    },
]


def render_route(item: dict) -> str:
    method_class = item["method"].lower()
    heading = f'<p><span class="method {method_class}">{e(item["method"])}</span><code class="route-path">{e(item["path"])}</code></p>'
    params = table(["Parameter", "Allowed value and default", "Meaning"], item["params"]) if item["params"] else '<p class="muted">This route has no query parameters or request body.</p>'
    body = table(["JSON field", "Allowed value", "Meaning"], item["body"]) if item.get("body") else ""
    examples = "".join(f'<h4>{e(label)}</h4>{code(body, "http" if body.startswith(("GET ","POST ","DELETE ")) else "json")}' for label, body in item["examples"])
    notes = list_html([e(note) for note in item["notes"]])
    source = source_links(item["files"])
    return f'''<section class="api-entry" id="{e(item["id"])}" data-search="{e(item["title"] + " " + item["path"] + " " + " ".join(p[0] for p in item["params"]))}">
  <h2>{e(item["title"])}</h2>{heading}<p>{e(item["description"])}</p>
  <h3>Request parameters</h3>{params}
  {"<h3>Request body</h3>" + body if body else ""}
  <h3>Request examples</h3>{examples}
  <h3>Call flow</h3><div class="sequence-wrap">{ROUTE_GRAPHS[item["graph"]]}</div>
  {endpoint_maps.section(item["graph"])}
  <p class="diagram-note">Diagram paths are relative to <code>backendmini/</code>. Related files are listed below.</p>{source}
  <h3>Response and notes</h3><p>{e(item["response"])}</p>{notes}
</section>'''


def page_content(page_id: str) -> str:
    if page_id == "reading":
        return docs.DIATAXIS
    if page_id == "openapi":
        return docs.OPENAPI
    if page_id == "c4":
        return docs.C4
    if page_id == "index":
        return INDEX
    if page_id == "audiences":
        return AUDIENCES
    if page_id == "setup":
        return SETUP
    if page_id == "api":
        return API_CONTENT
    if page_id == "architecture":
        return ARCHITECTURE
    if page_id == "graph-client":
        return GRAPH_CLIENT
    if page_id == "report":
        return REPORT
    if page_id == "developer":
        return DEVELOPER
    if page_id == "review":
        return REVIEW
    if page_id == "resources":
        return RESOURCES
    raise ValueError(page_id)


INDEX = r'''
<div class="pill-row"><span class="pill">FastAPI</span><span class="pill">Meta Graph API</span><span class="pill">Pydantic</span><span class="pill">Ollama</span><span class="pill">No database code</span></div>
<p>Meta Graph API Backend provides an API for one configured Facebook Page. It reads posts, comments, and replies from Meta. It can also create or delete replies and build comment reports.</p>
<p>The report endpoint uses a local Ollama decision model. The service returns counts and comment IDs. It does not store report data.</p>
<div class="note"><p class="note-title">Current scope</p><p>This backend does not connect to a database. It uses a Page access token from its environment. The API routes do not check the identity of the caller.</p></div>
<h2>Choose a guide</h2>
<div class="card-grid">
  <a class="card card-link" href="for-teams.html"><strong>For teams and stakeholders</strong><span>What the API and report do. What they do not do.</span></a>
  <a class="card card-link" href="getting-started.html"><strong>Getting started</strong><span>Set the Page token, start the backend, and open Swagger UI.</span></a>
  <a class="card card-link" href="api-reference.html"><strong>API reference</strong><span>Request paths, parameters, examples, responses, and route flows.</span></a>
  <a class="card card-link" href="architecture.html"><strong>Architecture</strong><span>See how folders, files, functions, and models connect.</span></a>
  <a class="card card-link" href="graph-client.html"><strong>Graph API client</strong><span>Learn how GraphClient builds requests and handles paging.</span></a>
  <a class="card card-link" href="comment-report.html"><strong>Comment report</strong><span>See how CommentReport classifies text and builds counts.</span></a>
  <a class="card card-link" href="developer-guide.html"><strong>Developer guide</strong><span>Add an endpoint, a Graph method, or a response field.</span></a>
  <a class="card card-link" href="code-review.html"><strong>Code review</strong><span>Read the current implementation findings and suggested fixes.</span></a>
</div>
<h2>Request flow</h2>
<ol class="steps">
  <li>FastAPI validates the path, query values, or request body.</li>
  <li>The router calls a service in the matching module.</li>
  <li>The service calls GraphClient or CommentReport.</li>
  <li>The library converts the result to Pydantic models. FastAPI returns JSON.</li>
</ol>
<h2>Key facts</h2>
<ul>
  <li>Meta credentials and model settings come from <code>.env</code>.</li>
  <li>The default Page request size is 100. The posts route uses 25 when the caller omits <code>pagination_size</code>.</li>
  <li>The report endpoint reads all comments and replies for one post. It does not accept a date range.</li>
  <li>The project dependency file contains database packages, but the current app and library modules do not import or use them.</li>
</ul>
<p>Open <a href="resources.html">PDFs and publishing</a> to preview the supplied guides and learn how to publish this site.</p>
'''


AUDIENCES = r'''
<h2>What this service does</h2>
<p>The service reads Facebook Page content through Meta Graph API. It returns that content as JSON.</p>
<p>A report request reads comments and replies for one post. A local decision model assigns an issue, sentiment, urgency, and spam label to each message.</p>
<h2>For a non-technical reader</h2>
<ol class="steps">
  <li>A caller gives the API a Page post ID.</li>
  <li>The backend asks Meta for the post comments and replies.</li>
  <li>The local model reviews each non-empty message.</li>
  <li>The backend returns counts and IDs. It does not save them in a database.</li>
</ol>
<h2>What the report means</h2>
<ul>
  <li><code>issues</code> counts the main topic for each classified message.</li>
  <li><code>sentiment</code> counts positive, neutral, and negative tone.</li>
  <li><code>urgency</code> counts routine and urgent messages.</li>
  <li><code>spam</code> lists IDs that the model classifies as spam.</li>
  <li><code>no_message</code> lists IDs with no text. The model does not classify these items.</li>
</ul>
<div class="warning"><p class="note-title">Review model results</p><p>The model gives a classification. It does not confirm a customer identity or verify an outage. A person must review important decisions.</p></div>
<h2>Important count detail</h2>
<p>The report requests a flat list. A comment and each reply are separate list items. Therefore, <code>total_customer_threads</code> counts returned comment and reply records. It does not count only top-level threads.</p>
<p><code>classified_customer_threads</code> counts non-empty items that are not spam. Spam and no-message items do not increase issue, sentiment, urgency, or classified counts.</p>
<h2>For API clients</h2>
<p>Use the paths in the <a href="api-reference.html">API reference</a>. Use the returned <code>next_cursor</code> as <code>after</code> when you request another page. Use <code>get_all=true</code> when you want the client to follow Meta pages.</p>
<div class="warning"><p class="note-title">Caller access</p><p>The current routes do not require caller authentication. The backend uses its configured Page token for each Meta request. Keep the service private until you add an access-control layer.</p></div>
<h2>For stakeholders</h2>
<p>This service can summarize public or accessible Page feedback. It can help a team find common topics and urgent comments. It is not a ticket system, CRM, customer database, or automatic decision system.</p>
<h2>Terms</h2>
'''+table(["Term","Meaning"],[["Page access token","A credential that lets the app call Meta for a selected Page."],["Graph API","Meta's HTTP API for Page, post, comment, and reply data."],["Cursor","A value from Meta that marks where the next page starts."],["Flat replies","Comments and replies in one list. Each reply keeps its parent ID."],["Nested replies","Replies stored in each parent comment's replies field."],["DTO","A Pydantic model that defines the API input or output shape."]])+r'''
'''


SETUP = r'''
<h2>Requirements</h2>
<ul><li>Python 3.13</li><li>uv</li><li>A Meta developer app and a Page access token</li><li>Ollama, if you use the report endpoint</li></ul>
<h2>Install project packages</h2>
<p>Open PowerShell in the <code>backendmini</code> folder. Run:</p>
'''+code("uv sync --python 3.13", "powershell")+r'''
<h2>Create the environment file</h2>
<p>Copy <code>.env.example</code> to <code>.env</code>. Set your Page ID and Page access token.</p>
'''+code("Copy-Item .env.example .env\n\nFB_PAGE_ID=YOUR_PAGE_ID\nFB_PAGE_ACCESS_TOKEN=YOUR_PAGE_ACCESS_TOKEN\nFB_GRAPH_API_VERSION=v27.0\nFB_PAGINATION_SIZE=100\nBACKEND_HOST=127.0.0.1\nBACKEND_PORT=8001\nBACKEND_DEBUG=false\nCORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000\nCOMMENT_ANALYZER_MODEL=tev1:0.8b\nCOMMENT_ANALYZER_BASE_URL=http://localhost:11434\nCOMMENT_ANALYZER_API_KEY=ollama", "powershell")+r'''
<div class="warning"><p class="note-title">Keep the token private</p><p>Do not commit <code>.env</code>. Do not add a real token to a screenshot, issue, or public document.</p></div>
<h2>Get the NovaByte Page ID and token</h2>
<ol class="steps">
  <li>Open <a href="https://developers.facebook.com/tools/explorer/" target="_blank" rel="noreferrer">Meta Graph API Explorer</a>.</li>
  <li>Select your app and the Graph API version in the explorer.</li>
  <li>Open the token selector. Select the NovaByte Page token.</li>
  <li>Send <code>GET /me?fields=id,name</code>.</li>
  <li>Check that the result name is NovaByte. Copy its id into <code>FB_PAGE_ID</code>.</li>
  <li>Copy the selected Page token into <code>FB_PAGE_ACCESS_TOKEN</code>.</li>
</ol>
<p>If you start with a user token, send <code>GET /me/accounts?fields=id,name,tasks</code> to list Pages that the user can access. Then select the Page token for NovaByte.</p>
<p>The supplied setup PDF shows how to create a developer app, a test Page, sample content, and tokens. It also shows direct Graph API requests for Page data, posts, comments, replies, reply creation, and deletion. Open it on the <a href="resources.html">PDFs and publishing</a> page.</p>
<h3>Permissions</h3>
<p>The setup PDF uses <code>pages_show_list</code>, <code>pages_read_engagement</code>, and <code>pages_read_user_content</code> for reads. It uses <code>pages_manage_engagement</code> for reply and delete operations.</p>
<p>Meta can change permission rules. Check the current requirements in the <a href="https://developers.facebook.com/docs/permissions/" target="_blank" rel="noreferrer">Meta permissions documentation</a>. Generate a new token after you change app permissions.</p>
<h2>Install the decision model</h2>
<p>Install <a href="https://ollama.com/download/windows" target="_blank" rel="noreferrer">Ollama for Windows</a>. Open the Ollama app, then download the configured model:</p>
'''+code("ollama --version\nollama pull tev1:0.8b\nollama list", "powershell")+r'''
<p>The backend connects to <code>http://localhost:11434</code>. Keep Ollama running when you call the report route. To use another model, change <code>COMMENT_ANALYZER_MODEL</code>. Use a decision model that supports TypeSafe SDK's <code>system_one</code> call.</p>
<h2>Start the backend</h2>
<p>Use either command from the <code>backendmini</code> folder.</p>
'''+code("uv run fastapi dev main.py", "powershell")+r'''
<p>FastAPI dev uses port 8000 by default. Open <a href="http://127.0.0.1:8000/docs">http://127.0.0.1:8000/docs</a>.</p>
'''+code("uv run python main.py", "powershell")+r'''
<p><code>main.py</code> uses <code>BACKEND_HOST</code> and <code>BACKEND_PORT</code>. The example file sets port 8001. Open <a href="http://127.0.0.1:8001/docs">http://127.0.0.1:8001/docs</a>.</p>
<h2>Check service status</h2>
<ul><li><code>GET /health</code> checks that the FastAPI process responds.</li><li><code>GET /ready</code> checks the Meta client configuration.</li><li><code>/docs</code> shows the live OpenAPI reference.</li></ul>
<h2>Common setup errors</h2>
'''+table(["Problem","Check"],[["META_NOT_CONFIGURED","Set FB_PAGE_ID and FB_PAGE_ACCESS_TOKEN in backendmini/.env."],["META_TOKEN_INVALID or META_TOKEN_EXPIRED","Select a Page access token and generate it again if required."],["META_PERMISSION_DENIED","Check Page tasks, app permissions, and the selected token."],["Report model connection error","Open Ollama and check COMMENT_ANALYZER_BASE_URL and the model name."],["Ollama model not found","Run ollama pull tev1:0.8b or use a model name that exists in ollama list."]])+r'''
'''


API_CONTENT = r'''
<p>The route list below matches the current FastAPI routers. Use a full post ID or comment ID from Meta.</p>
<label class="sr-only" for="route-filter">Filter endpoints</label><input id="route-filter" class="route-filter" type="search" placeholder="Filter endpoints by path or name">
<p id="route-empty" class="empty-search" hidden>No matching endpoints.</p>
<nav class="route-jump" aria-label="Endpoint index">'''+"".join(f'<a data-search="{e(item["title"]+" "+item["path"])}" href="#{e(item["id"])}"><span class="method {item["method"].lower()}">{e(item["method"])}</span>{e(item["title"])}<code>{e(item["path"])}</code></a>' for item in API_ROUTES)+r'''</nav>
<h2>Health and status</h2>
'''+render_route(API_ROUTES[0])+render_route(API_ROUTES[1])+r'''
<h2>Posts</h2>
'''+render_route(API_ROUTES[2])+render_route(API_ROUTES[3])+render_route(API_ROUTES[4])+r'''
<h2>Comments and replies</h2>
'''+render_route(API_ROUTES[5])+render_route(API_ROUTES[6])+render_route(API_ROUTES[7])+render_route(API_ROUTES[8])+render_route(API_ROUTES[9])+render_route(API_ROUTES[10])+r'''
<h2>Reports</h2>
'''+render_route(API_ROUTES[11])+r'''
<h2>Common errors</h2>
<p>Graph client errors use an error object. FastAPI request validation errors use FastAPI's default detail format.</p>
'''+table(["HTTP status","Error code","Cause"],[["400","META_BAD_REQUEST","Invalid Graph request or client input."],["401","META_TOKEN_INVALID / META_TOKEN_EXPIRED","The Page token is invalid or expired."],["403","META_PERMISSION_DENIED","The token or Page does not have the required access."],["429","META_RATE_LIMIT","Meta rate limit reached."],["502","META_API_ERROR / META_INVALID_RESPONSE / COMMENT_REPORT_ERROR","Meta returned an error, the response shape was invalid, or report analysis failed."],["503","META_NOT_CONFIGURED","Required Page settings are missing."],["504","META_NETWORK_ERROR","The backend could not reach Meta before the request timeout."],["422","FastAPI validation error","A path, query, or request body value is invalid."],["500","INTERNAL_ERROR","An unexpected error occurred in the backend."]])+r'''
<h3>Meta error example</h3>
'''+code("{\n  \"error\": {\n    \"code\": \"META_API_ERROR\",\n    \"message\": \"Message from Meta\",\n    \"meta_code\": 100,\n    \"fbtrace_id\": \"meta-trace-id\"\n  }\n}", "json")+r'''
<h2>Response model summary</h2>
'''+table(["Endpoint type","Pydantic response"],[["Posts collection","PostPageResponseDTO → FBPostPage → list[FBPost]"],["Page information","PageResponseDTO → FBPage"],["Comment or reply page","CommentPageResponseDTO → FBCommentPage → list[FBComment]"],["Comment threads","CommentListResponseDTO → ItemListDTO[FBComment]"],["Create or delete comment","MutationResponseDTO"],["Comment report","CommentReportResponseDTO → CommentReportDTO"]])+r'''
<h3>Fields in post and comment models</h3>
'''+table(["Model","Current fields and values"],[["FBPost","id, created_time, permalink_url, full_picture, message, story, is_hidden, admin_creator, shares, comments summary, reaction summary, and attachments."],["FBComment","id, created_time, message, author, parent, like_count, comment_count, permalink_url, is_hidden, attachment, reactions, and replies."],["FBPage","id, name, about, category, fan_count, followers_count, and link."],["Reaction counts","like, love, care, haha, wow, sad, and angry. The models also expose summary totals where Meta returns them."]])+r'''
<p>See <a href="developer-guide.html#change-fields">Change post or comment fields</a> for the Graph field list and Pydantic model path.</p>
'''


ARCHITECTURE = f'''
<p>The app creates one GraphClient at startup. A route gets it from GraphClientDependency. The route passes it to its module service.</p>
<section class="overview-root" data-explore-root>
  <p class="instructions" data-explore-ui hidden>Focus or hover a component to trace its connections. Click or press Enter to pin it. Press Escape to reset the map.</p>
  <div class="map">
    <div class="controls" data-explore-ui hidden><fieldset><legend>Show connections</legend>
      <label><input type="checkbox" data-filter="http" checked> HTTP</label>
      <label><input type="checkbox" data-filter="python" checked> Python calls</label>
      <label><input type="checkbox" data-filter="graph" checked> Meta Graph API</label>
      <label><input type="checkbox" data-filter="model" checked> Decision model</label>
    </fieldset><button type="button" data-reset>Reset map</button></div>
    <div class="diagram-container">{OVERVIEW}</div>
    <p role="status" data-status data-explore-ui hidden data-overview="All connections are shown." data-none="No connection type is selected.">All connections are shown.</p>
    <p class="overview-caption">Post and comment routes use GraphClient. The report route also calls CommentReport and Ollama.</p>
  </div>
  <dl class="component-details">
    <div data-detail="caller"><dt>API caller</dt><dd>Postman, Swagger UI, or a client app sends an HTTP request.</dd></div>
    <div data-detail="app"><dt>FastAPI app</dt><dd>Loads settings, creates the GraphClient, adds CORS middleware, and registers error handlers.</dd></div>
    <div data-detail="router"><dt>Routers</dt><dd>Posts, comments, and reports use separate router modules.</dd></div>
    <div data-detail="service"><dt>Services</dt><dd>Each service connects route functions to GraphClient or CommentReport.</dd></div>
    <div data-detail="graph"><dt>GraphClient</dt><dd>Builds Meta requests, follows pagination, and validates returned JSON with Pydantic.</dd></div>
    <div data-detail="meta"><dt>Meta Graph API</dt><dd>Returns Page, post, comment, and reply data.</dd></div>
    <div data-detail="report"><dt>CommentReport</dt><dd>Classifies non-empty comment text and builds report counts.</dd></div>
    <div data-detail="ollama"><dt>Ollama</dt><dd>Runs the configured local decision model.</dd></div>
  </dl>
</section>
<script data-diagram-explore>{EXPLORE_JS}</script>
<h2>Application startup</h2>
<p>The entry point starts the app. The app registers the routers and creates the shared client during its lifespan.</p>
<div class="sequence-wrap">{STARTUP_FLOW}</div>
<p>Paths in diagrams are relative to <code>backendmini/</code> unless they identify an external service. A wildcard denotes the matching feature module.</p>
<h2>Folder map</h2>
<p>Routers handle HTTP input. Services connect routers to libraries. The libraries call Meta or the local decision model.</p>
'''+code('''backendmini/
├── main.py                              # Starts uvicorn with host and port from config
├── .env.example                         # Example settings. Copy to .env
├── app/
│   ├── main.py                          # Creates FastAPI app and lifespan
│   ├── core/
│   │   ├── config.py                    # Reads environment settings
│   │   ├── dependencies.py               # Provides GraphClientDependency
│   │   ├── exceptions.py                 # App and client exception imports
│   │   ├── exception_handlers.py         # Maps errors to HTTP JSON responses
│   │   └── logging.py                    # Configures logging
│   ├── api/
│   │   ├── tags.py                       # OpenAPI tag descriptions
│   │   └── v1/router.py                  # Registers feature routers under /api/v1
│   ├── shared/
│   │   ├── schemas.py                    # Shared request, response, error DTOs
│   │   ├── dtos.py                       # Shared DTO definitions
│   │   └── types.py                      # Shared annotated types
│   └── modules/
│       ├── posts/{router,service}.py      # Post and Page routes and service
│       ├── comments/{router,service}.py   # Comment, reply, and thread routes
│       └── report/{router,service}.py     # Post comment report route
├── libs/
│   ├── meta_graph_client/
│   │   ├── client.py                     # GraphClient methods and HTTP handling
│   │   ├── models.py                     # Meta Pydantic models and page envelopes
│   │   └── exceptions.py                 # Typed Graph client errors
│   └── comment_analyzer/
│       ├── report.py                     # CommentReport and model calls
│       └── models.py                     # Report count DTOs
├── docs/                                 # Supplied PDF and Word guides
└── architecture-guide/                   # This static documentation site''', 'text')+r'''
<h2>How the files connect</h2>
'''+table(["Step","File or function","What it does"],[["1","main.py → app/main.py","Starts the app or creates the FastAPI application."],["2","app/core/config.py","Loads Page ID, Page token, Graph version, page size, and model settings."],["3","app/main.py lifespan","Creates GraphClient and validates the token with Meta's /me endpoint."],["4","app/api/v1/router.py","Adds the posts, comments, and report routers under /api/v1."],["5","app/core/dependencies.py · get_graph_client()","Provides the app's shared GraphClient to route functions."],["6","module router.py","Validates HTTP parameters, receives the client dependency, and calls the matching service."],["7","module service.py","Calls a GraphClient method or the report class."],["8","libs/meta_graph_client/client.py","Calls Meta and converts response data to typed models."],["9","app/core/exception_handlers.py","Converts known exceptions to HTTP status codes and JSON." ]])+r'''
<h2>Example: read posts</h2>
<p>The posts route calls PostService. PostService calls GraphClient. GraphClient requests Page posts and returns FBPostPage.</p>
'''+list_html([gh("app/modules/posts/router.py", "posts/router.py · get_posts()"),gh("app/modules/posts/service.py", "posts/service.py · PostService.get_all_posts()"),gh("libs/meta_graph_client/client.py", "meta_graph_client/client.py · GraphClient.get_all_posts()"),gh("libs/meta_graph_client/models.py", "meta_graph_client/models.py · FBPost and FBPostPage"),gh("app/modules/posts/models/schemas.py", "posts/models/schemas.py · PostPageResponseDTO")])+r'''
<h2>Middleware and errors</h2>
<p>The app adds CORS middleware. It controls which browser origins can call the service. The current app allows GET requests only.</p>
<p>GraphClient raises typed exceptions. The registered handlers return JSON error objects. See <a href="code-review.html">Code review</a> for current findings.</p>
<h2>Data storage</h2>
<p>The current app code does not connect to a database. The app reads Meta data, returns it, and creates a report in memory.</p>
'''


GRAPH_CLIENT = r'''
<h2>What GraphClient does</h2>
<p><code>GraphClient</code> is the Meta HTTP client. It adds the Page token, sends requests, checks Graph errors, follows paging links, and creates typed Pydantic models.</p>
<h2>Creation and startup check</h2>
<p>The lifespan in <code>app/main.py</code> creates one client. The client opens a <code>requests.Session</code> and calls <code>validate_inputs()</code>. It checks the token against <code>GET /me?fields=id,name</code>.</p>
'''+code('''with GraphClient(
    token=PAGE_ACCESS_TOKEN,
    page_id=PAGE_ID,
    base_url="https://graph.facebook.com/v27.0",
    pagination_size=25,
) as client:
    page = client.get_all_posts(pagination_size=25)
    next_page = client.get_all_posts(
        pagination_size=25,
        after=page.next_cursor,
    )''', 'python')+r'''
<p>The constructor validates <code>pagination_size</code> from 1 to 1,000. A context manager closes the session when the work is complete.</p>
<h2>Public methods</h2>
'''+table(["Method","Graph request or result"],[["get_page_info()","GET /{page_id}. Returns FBPage."],["get_all_posts()","GET /{page_id}/posts. Returns one page or follows all pages."],["get_post_details(post_id)","GET /{post_id}. Returns FBPost."],["get_comments_page(post_id)","GET /{post_id}/comments. Returns a FBCommentPage."],["get_comments(post_id)","Yields comments from /{post_id}/comments. Can request top-level only or a flat stream."],["get_replies_page(comment_id)","GET /{comment_id}/comments. Returns a FBCommentPage."],["get_replies(comment_id)","Yields replies to one comment."],["get_comment_details(comment_id)","GET /{comment_id}. Returns FBComment."],["get_comment_threads(post_id)","Reads comments and builds nested reply trees."],["create_reply(comment_id, message)","POST /{comment_id}/comments."],["delete_comment(comment_id)","DELETE /{comment_id}."]])+r'''
<h2 id="pagination">Pagination</h2>
<p>This example follows posts through the client. When <code>get_all=False</code>, the client returns one page with its cursor. When <code>get_all=True</code>, it follows available next links until the end or the requested total limit.</p>
<div class="sequence-wrap">'''+PAGINATION_FLOW+r'''</div>
<h3>One page</h3>
<p><code>_request_collection_page()</code> sends one request. It can add an <code>after</code> cursor. It returns items, has_more, and next_cursor.</p>
<h3>All pages</h3>
<p><code>_paginate()</code> reads Meta's <code>paging.next</code> URL until no next URL remains. It stops when it reaches max_results, if set.</p>
<p><code>get_all_posts()</code> uses _request_collection_page() for load-more mode. It uses _paginate() when get_all=True. In that mode, after is ignored. pagination_size still controls each Meta request.</p>
<p>Comment and reply page methods use the same two modes. The comment-threads route always follows Meta pages. It uses max_threads to cap top-level comments when requested.</p>
<h3>Safety check for next links</h3>
<p><code>_validate_pagination_url()</code> checks that a paging URL starts with the configured Graph API base URL before the client requests it.</p>
<h2>Request and response handling</h2>
'''+table(["Function","Role"],[["_collection_params()","Adds the fields and the configured or requested page size."],["_build_fields()","Adds required fields such as id and created_time."],["_send_request()","Adds the Page access token and calls _request_url()."],["_request_url()","Uses requests.Session and applies the timeout."],["_raise_for_graph_error()","Parses the JSON response and raises a typed error for Meta failures."],["_to_model()","Validates Graph JSON with a Pydantic model."],["_to_utc_datetime() / _to_until_bound()","Converts date filters to UTC timestamps. A date-only until includes the full day." ]])+r'''
<h2>Fields requested from Meta</h2>
<p>GraphClient keeps field lists beside the API methods. Add a Graph field there and add a typed model field when you need the value in the response.</p>
'''+table(["Field list","Current contents"],[["POST_FIELDS","id, message, story, permalink_url, created_time, admin_creator, full_picture, shares, is_hidden, attachments, comment summary, and reaction summaries."],["COMMENT_FIELDS","id, message, created_time, attachment, from, parent, like_count, comment_count, permalink_url, is_hidden, and reaction summaries."],["PAGE_FIELDS","id, name, about, category, fan_count, followers_count, and link."]])+r'''
<h3>Post field list</h3>
'''+code('''POST_FIELDS = [
    "id", "message", "story", "permalink_url", "created_time",
    "admin_creator", "full_picture", "shares", "is_hidden",
    "attachments{url,media,media_type}",
    "comments.limit(0).summary(true)",
    "reactions.type(LIKE).limit(0).summary(true).as(like)",
    "reactions.type(LOVE).limit(0).summary(true).as(love)",
    "reactions.type(CARE).limit(0).summary(true).as(care)",
    "reactions.type(HAHA).limit(0).summary(true).as(haha)",
    "reactions.type(WOW).limit(0).summary(true).as(wow)",
    "reactions.type(SAD).limit(0).summary(true).as(sad)",
    "reactions.type(ANGRY).limit(0).summary(true).as(angry)",
]''', 'python')+r'''
<h3>Comment field list</h3>
'''+code('''COMMENT_FIELDS = [
    "id", "message", "created_time", "attachment", "from", "parent{id}",
    "like_count", "comment_count", "permalink_url", "is_hidden",
    "reactions.type(LIKE).limit(0).summary(true).as(like)",
    "reactions.type(LOVE).limit(0).summary(true).as(love)",
    "reactions.type(CARE).limit(0).summary(true).as(care)",
    "reactions.type(HAHA).limit(0).summary(true).as(haha)",
    "reactions.type(WOW).limit(0).summary(true).as(wow)",
    "reactions.type(SAD).limit(0).summary(true).as(sad)",
    "reactions.type(ANGRY).limit(0).summary(true).as(angry)",
]''', 'python')+r'''
<h2>Models</h2>
<p>The client converts Graph JSON to library models. The service returns the result to the route, where FastAPI applies the response model when one is declared.</p>
<div class="sequence-wrap">'''+MODEL_FLOW+r'''</div>
<p><code>FBModel</code> ignores unknown Graph fields, allows field aliases, and is frozen. A field that is not declared in a model is not kept.</p>
<p><code>FBPost</code>, <code>FBComment</code>, and <code>FBPage</code> are in <code>libs/meta_graph_client/models.py</code>. Page envelopes are <code>FBPostPage</code> and <code>FBCommentPage</code>.</p>
<p>Use the same FBComment model for comments and replies. Replies can have a parent, a reaction count group, an attachment, and nested replies.</p>
'''+table(["Meta response field","Pydantic field or property","Output shape"],[["admin_creator","FBPost.admin_creator","Nested FBProfile with id and name. Current output does not create separate admin_creator_id or admin_creator_name properties."],["attachments{url,media,media_type}","FBPost.attachments","FBAttachmentsEdge.data contains FBAttachment items. Each item can include url, media_type, media.image.src, and media.source."],["reactions...as(like/love/...)","FBPost.reactions and FBComment.reactions","Typed count fields read summary.total_count. The model stores a count for like, love, care, haha, wow, sad, and angry."],["from","FBComment.author","Field alias maps Meta's from object to author."],["attachment","FBComment.attachment","Nested comment attachment with media, target, title, type, and URL."],["comments.limit(0).summary(true)","FBPost.comments.summary.total_count","The post comment_count property reads the summary count."],["shares","FBPost.shares.count","The post share_count property reads the count." ]])+r'''
<h2>Errors</h2>
<p>GraphClient errors use <code>GraphClientError</code> as the base class. Its subclasses identify input, network, response, token, permission, rate-limit, and Graph API errors.</p>
'''+table(["Exception","Handler result"],[["ConfigurationError / InvalidRequestError","400 META_BAD_REQUEST"],["InvalidAccessToken / ExpiredAccessToken","401 META_TOKEN_INVALID / META_TOKEN_EXPIRED"],["PermissionDeniedError / InvalidPageIDError","403 META_PERMISSION_DENIED"],["RateLimitError","429 META_RATE_LIMIT"],["NetworkError","504 META_NETWORK_ERROR"],["InvalidResponse","502 META_INVALID_RESPONSE"],["FacebookAPIError","META_API_ERROR, with Meta error fields when available"]])+r'''
<p>See <a href="developer-guide.html">Developer guide</a> to add a Graph method and its Pydantic model.</p>
'''


REPORT = r'''
<h2>Report path</h2>
<p>The report route takes one post ID. The report service loads a flat list of comments and replies. It passes that list to CommentReport.</p>
<div class="sequence-wrap">'''+CLASS_FLOW+r'''</div>
<h2>CommentReport class</h2>
'''+table(["Function","Role"],[["__init__()","Checks model and URL settings. Creates the TypeSafe question objects once."],["_validate_comments()","Checks that each item has a non-empty id and a string or missing message."],["_questions()","Defines issue, sentiment, urgency, and spam choices and criteria."],["create_report()","Skips blank text. Calls TypeSafeClient.system_one() for each other message. Checks labels and counts results."]])+r'''
<h2 id="classification">Classification choices</h2>
'''+table(["Field","Allowed values"],[["issue","mobile_data, coverage, billing, calls, top_ups, sms, sim_activation, app_access, other"],["sentiment","positive, neutral, negative"],["urgency","routine, urgent"],["spam","spam, not_spam"]])+r'''
<p>The criteria in <code>_questions()</code> define each label. For example, network signal problems map to coverage. Data speed or quota problems map to mobile_data.</p>
<h2>What happens to each item</h2>
<ol class="steps">
 <li>If the message is empty, add its ID to no_message and skip model classification.</li>
 <li>Call <code>TypeSafeClient.system_one()</code> with the comment text and the cached question schema.</li>
 <li>Check that every returned label is valid.</li>
 <li>If the item is spam, add its ID to spam and skip the other count groups.</li>
 <li>For other items, add one issue, one sentiment, one urgency, and one classified count.</li>
</ol>
<h2>Report response</h2>
'''+code('''{
  "data": {
    "total_customer_threads": 2,
    "classified_customer_threads": 1,
    "issues": {"mobile_data": 1, "coverage": 0, "billing": 0, "calls": 0,
                "top_ups": 0, "sms": 0, "sim_activation": 0, "app_access": 0, "other": 0},
    "sentiment": {"positive": 0, "neutral": 0, "negative": 1},
    "urgency": {"routine": 0, "urgent": 1},
    "spam": {"count": 0, "comment_ids": []},
    "no_message": {"count": 1, "comment_ids": ["COMMENT_ID"]}
  }
}''', 'json')+r'''
<p>Counts above are examples. The route wraps the result in <code>data</code>. Pydantic classes in <code>libs/comment_analyzer/models.py</code> define count fields and non-negative constraints.</p>
<h2>Configuration</h2>
'''+table(["Setting","Default in .env.example","Purpose"],[["COMMENT_ANALYZER_MODEL","tev1:0.8b","Ollama model name."],["COMMENT_ANALYZER_BASE_URL","http://localhost:11434","Local Ollama API address."],["COMMENT_ANALYZER_API_KEY","ollama","Client value for the local TypeSafe SDK." ]])+r'''
<p>ReportService creates CommentReport at module load with these settings. CommentReport uses a 120-second timeout by default.</p>
<h2>Limits of the result</h2>
<ul><li>The model classifies text. It does not verify the customer's account or service state.</li><li>The current endpoint loads all pages before it returns.</li><li>The report has no since, until, after, max_results, or date range input.</li><li>The route maps a CommentReportError to HTTP 502 COMMENT_REPORT_ERROR.</li></ul>
<p>See the <a href="api-reference.html#comment-report">report endpoint</a> for the full path and response contract.</p>
'''


DEVELOPER = f'''
<h2>Before you start</h2>
<p>Keep each HTTP route in its feature module. Put Meta requests in GraphClient. Put request and response shapes in Pydantic models. Add a short route description so Swagger UI can explain the operation.</p>
<h2>Add an endpoint</h2>
<div class="sequence-wrap">{NEW_ENDPOINT_FLOW}</div>
<ol class="steps">
 <li>Add or update the GraphClient method in <code>libs/meta_graph_client/client.py</code>.</li>
 <li>Add a model in <code>libs/meta_graph_client/models.py</code> if Meta returns a new shape or field.</li>
 <li>Add a service function in the feature module.</li>
 <li>Add the router function with path, query, or body validation and a response_model.</li>
 <li>Register the router in <code>app/api/v1/router.py</code> if this is a new module.</li>
 <li>Add an OpenAPI tag and clear parameter descriptions.</li>
 <li>Add the route to this site's API reference and flow diagrams.</li>
</ol>
<h3>Small example</h3>
'''+code('''# libs/meta_graph_client/client.py
def get_example(self, object_id: str) -> FBExample:
    payload = self._send_request("GET", object_id, {"fields": "id,name"})
    return self._to_model(FBExample, payload)

# app/modules/examples/service.py
class ExampleService:
    @staticmethod
    def get_example(client: GraphClient, object_id: str) -> FBExample:
        return client.get_example(object_id)

# app/modules/examples/router.py
@router.get("/{object_id}", response_model=ExampleResponseDTO)
def get_example(object_id: str, client: GraphClientDependency):
    return ExampleResponseDTO(data=ExampleService.get_example(client, object_id))''', 'python')+r'''
<h2 id="change-fields">Change post or comment fields</h2>
<p>For a Meta field, update both the requested field list and the Pydantic model when the output needs that value.</p>
<ol class="steps">
 <li>Add the field to <code>POST_FIELDS</code> or <code>COMMENT_FIELDS</code> in <code>libs/meta_graph_client/client.py</code>.</li>
 <li>Add the matching typed field to <code>FBPost</code> or <code>FBComment</code> in <code>libs/meta_graph_client/models.py</code>.</li>
 <li>For nested data, add a Pydantic model for the nested object and use it as a model field.</li>
 <li>If the endpoint wraps the model, check its response DTO in <code>app/modules/posts/models/schemas.py</code> or <code>app/modules/comments/models/schemas.py</code>.</li>
 <li>Update the API docs and examples.</li>
</ol>
<p><code>FBModel</code> uses <code>extra="ignore"</code>. Meta fields that are not declared on the model are discarded after validation.</p>
<h3>Example: add a post field</h3>
'''+code('''# libs/meta_graph_client/client.py
POST_FIELDS = [
    # existing fields ...
    "full_picture",
    "attachments{url,media,media_type}",
]

# libs/meta_graph_client/models.py
class FBPost(FBModel):
    full_picture: str | None = None
    attachments: FBAttachmentsEdge | None = None''', 'python')+r'''
<h2>Configure a query parameter</h2>
<p>Add a typed parameter to the route. Use <code>Query()</code> to set allowed values, defaults, and text for Swagger UI. Pass the value through the service to GraphClient.</p>
'''+code('''pagination_size: Annotated[
    int,
    Query(ge=1, le=100, description="Requested posts per Meta page."),
] = 25''', 'python')+r'''
<h2>Configure errors</h2>
<p>Raise a specific library error when a request or response fails. Register a handler in <code>app/core/exception_handlers.py</code> if the new error needs its own status or code. For app-level errors, raise <code>AppException</code>.</p>
<p>Keep error messages useful, but do not put access tokens or private customer content in them.</p>
<h2>Configuration</h2>
<p>Add environment variables to <code>.env.example</code>. Read them in <code>app/core/config.py</code>. Pass them from the app or service to the object that uses them. Do not commit real values in <code>.env</code>.</p>
<h2>Keep this site current</h2>
<p>When a route or model changes, update the matching page in <code>architecture-guide</code>. Update the endpoint graph if the call path changes. Keep the linked PDF guidance separate from current API behavior.</p>
'''


REVIEW = r'''
<p>This page records issues found in the current source. It does not change backend code. Re-check each item when the code changes.</p>
<h2>Findings</h2>
'''+table(["Priority","File","Finding","Effect","Suggested action"],[
 ["High","app/main.py · CORS setup","CORS allows only GET. The API also defines POST and DELETE routes.","Browser clients on another origin may fail preflight when creating or deleting a reply.","Add only the required methods, such as GET, POST, DELETE, and OPTIONS, or use a tested middleware setup."],
 ["High","app/core/dependencies.py","The dependency returns app.state.graph_client without checking its type. Startup can store a GraphClientError object there if validation fails.","A route can receive an exception object where a GraphClient is expected. FastAPI then returns a generic 500 instead of a clear readiness or configuration response.","Check that the state contains GraphClient. Otherwise raise a controlled 503 error."],
 ["Medium","libs/meta_graph_client/client.py · _request_collection_page","The method is defined twice, around lines 780 and 816.","The second definition replaces the first when Python loads the class. Future edits to the first copy have no effect.","Keep one method definition and remove the duplicate after comparing both bodies."],
 ["Medium","app/modules/posts/router.py and app/modules/comments/router.py","The single post and single comment routes do not declare response_model or return type annotations.","OpenAPI cannot show the same validated response contract as the other routes.","Add FBPost and FBComment response models and return annotations."],
 ["Medium","app/main.py · CORS","Origins come from configuration, but the default allows only localhost frontends on port 3000.","A frontend from another origin needs an explicit CORS_ORIGINS value.","Document the required origin and keep the allowlist narrow."],
 ["Review","pyproject.toml","The dependency list includes database packages, while current app and library code does not use a database.","The install set can make the service look as if it has a database feature.","Confirm whether these packages are needed by another tool. Remove unused packages only after checking project usage."],
 ["Review","API routes","Routes do not require caller authentication.","Anyone who can reach the service can use its configured Page token through the API, including routes that create or delete comments.","Restrict network access or add authentication and authorization before exposing the service beyond a trusted environment."],
 ["Review","app/modules/report/service.py","The report endpoint reads all comments and replies and then classifies them one by one.","Large posts can take a long time and call the local model many times in one request.","Measure real response times. Consider an explicit cap, background job, or progress stream if needed."],
])+r'''
<h2>How the error path works</h2>
<svg class="error-flow" viewBox="0 0 960 156" role="img" aria-labelledby="error-flow-title error-flow-desc" xmlns="http://www.w3.org/2000/svg">
 <title id="error-flow-title">Meta error response path</title>
 <desc id="error-flow-desc">GraphClient turns a Meta error into a typed exception. FastAPI maps the exception to a status and JSON error body.</desc>
 <defs><marker id="error-arrow" markerWidth="8" markerHeight="7" refX="7" refY="3.5" orient="auto"><path d="M0 0L8 3.5L0 7Z" fill="#7a8492"/></marker></defs>
 <g fill="var(--paper)" stroke="var(--rule-strong)" stroke-width="1.5">
  <rect x="16" y="44" width="190" height="64" rx="5"/><rect x="270" y="44" width="190" height="64" rx="5"/><rect x="524" y="44" width="190" height="64" rx="5"/><rect x="778" y="44" width="166" height="64" rx="5"/>
 </g>
 <g fill="var(--ink)" font-family="system-ui,sans-serif" font-size="13" font-weight="600" text-anchor="middle">
  <text x="111" y="70">Meta Graph API</text><text x="365" y="70">GraphClient</text><text x="619" y="70">FastAPI handler</text><text x="861" y="70">HTTP JSON</text>
 </g>
 <g fill="var(--muted)" font-family="monospace" font-size="10" text-anchor="middle">
  <text x="111" y="89">error body</text><text x="365" y="89">libs/meta_graph_client/client.py</text><text x="619" y="89">app/core/exception_handlers.py</text><text x="861" y="89">error object</text>
 </g>
 <g fill="none" stroke="#7a8492" stroke-width="1.5" marker-end="url(#error-arrow)"><path d="M206 76H260"/><path d="M460 76H514"/><path d="M714 76H768"/></g>
</svg>
<ol class="steps">
 <li>GraphClient raises a typed GraphClientError subclass.</li>
 <li>FastAPI runs the registered handler from <code>app/core/exception_handlers.py</code>.</li>
 <li>The handler returns an HTTP status and an <code>error</code> JSON object.</li>
 <li>ReportService errors are wrapped by the report route as HTTP 502 <code>COMMENT_REPORT_ERROR</code>.</li>
 <li>FastAPI validation errors use its default HTTP 422 response shape.</li>
</ol>
<h2>Review boundary</h2>
<p>The review covers the files in this repository at the time this page was written. It is not a security audit. Test authorization and error behavior before deployment.</p>
<p>Open <a href="assets/pdfs/Facebook%20Comment%20Analyzer%20API%20Guide.pdf">the API PDF</a> for its original user guide. The source code is the authority for the current implementation.</p>
'''


RESOURCES = r'''
<h2>Project guides</h2>
<p>The repository includes two PDF guides. The site generator copies each guide into <code>assets/pdfs</code>. The Pages workflow uploads these files with the HTML site. Use the download links if your browser does not display a preview.</p>
<h3>Meta Graph API setup and testing guide</h3>
<p>This guide shows how to create and configure a Meta app, obtain a Page token, find the NovaByte Page ID, and test Page, post, comment, reply, create-reply, and delete requests in Graph API Explorer.</p>
<p><a href="assets/pdfs/Meta%20Graph%20API%20(Setup%20and%20Testing%20Guide).pdf" download>Download the Meta setup PDF</a> · <a href="assets/pdfs/Meta%20Graph%20API%20(Setup%20and%20Testing%20Guide).docx" download>Download the Word file</a></p>
<details class="pdf-preview"><summary>Preview the Meta setup PDF</summary><iframe title="Meta Graph API setup and testing guide PDF" loading="lazy" src="assets/pdfs/Meta%20Graph%20API%20(Setup%20and%20Testing%20Guide).pdf"></iframe></details>
<h3>Facebook Comment Analyzer API guide</h3>
<p>This guide covers local setup, environment settings, API routes, pagination, response examples, and the comment report.</p>
<p><a href="assets/pdfs/Facebook%20Comment%20Analyzer%20API%20Guide.pdf" download>Download the API PDF</a> · <a href="assets/pdfs/Facebook%20Comment%20Analyzer%20API%20Guide.docx" download>Download the Word file</a></p>
<details class="pdf-preview"><summary>Preview the API guide PDF</summary><iframe title="Facebook Comment Analyzer API guide PDF" loading="lazy" src="assets/pdfs/Facebook%20Comment%20Analyzer%20API%20Guide.pdf"></iframe></details>
<div class="warning"><p class="note-title">Check current behavior</p><p>The PDFs are reference material. The route and schema pages on this site describe the code that is currently in the repository. Meta permissions can change. Check Meta's current documentation before you create a production token.</p></div>
<h2>Publish with GitHub Pages</h2>
<p>The site is static HTML, CSS, JavaScript, and PDF files. It does not need a build service or server.</p>
<ol class="steps">
 <li>Keep the workflow file in <code>.github/workflows</code>.</li>
 <li>Set the workflow upload path to <code>backendmini/architecture-guide</code>.</li>
 <li>Open the repository Settings, then Pages. Set the source to GitHub Actions.</li>
 <li>Commit and push to <code>main</code>, or run the workflow manually.</li>
 <li>The action uploads this folder as the Pages site root. Its <code>index.html</code> is the home page.</li>
</ol>
<p>Site URL: <a href="https://madhuryapasan.github.io/Facebook-Comment-Analyzer/">https://madhuryapasan.github.io/Facebook-Comment-Analyzer/</a>.</p>
<p>See GitHub's <a href="https://docs.github.com/en/pages/getting-started-with-github-pages/configuring-a-publishing-source-for-your-github-pages-site" target="_blank" rel="noreferrer">publishing source guide</a>.</p>
'''


def source_links(paths: list[str]) -> str:
    links = " ".join(gh(path) for path in paths)
    return f'<p class="source-links"><strong>Source:</strong> {links}</p>'


def list_html(items: list[str]) -> str:
    return "<ul>" + "".join(f"<li>{item}</li>" for item in items) + "</ul>"


def main() -> None:
    (SITE / "assets").mkdir(parents=True, exist_ok=True)
    pdf_source = ROOT / "docs"
    pdf_destination = SITE / "assets" / "pdfs"
    pdf_destination.mkdir(parents=True, exist_ok=True)
    for filename in (
        "Meta Graph API (Setup and Testing Guide).pdf",
        "Meta Graph API (Setup and Testing Guide).docx",
        "Facebook Comment Analyzer API Guide.pdf",
        "Facebook Comment Analyzer API Guide.docx",
    ):
        shutil.copy2(pdf_source / filename, pdf_destination / filename)
    pages = {
        "reading": ("Documentation map", "Find a tutorial, a task guide, a reference, or an explanation.", "Start here"),
        "openapi": ("OpenAPI guide", "Use the generated API reference and trace its schemas to Python models.", "Use the API"),
        "c4": ("C4 architecture diagrams", "See the system and its components at three levels.", "Understand the code"),
        "index": ("Meta Graph API Backend documentation", "A practical guide to the FastAPI service, Meta Graph API client, endpoints, and report.", "Project guide"),
        "audiences": ("For teams and stakeholders", "What the backend does, what the report counts, and what a caller should know.", "Start here"),
        "setup": ("Getting started", "Configure a Page token and Ollama, start the backend, and open the live API docs.", "Use the API"),
        "api": ("API reference", "Current routes, parameters, examples, response models, errors, and call flows.", "Use the API"),
        "architecture": ("Architecture", "See the folders, files, functions, models, and external services that form the Meta Graph API Backend.", "Understand the code"),
        "graph-client": ("Meta Graph API client", "Understand GraphClient requests, fields, Pydantic models, pagination, and errors.", "Understand the code"),
        "report": ("Comment report", "Understand how comments reach CommentReport and how its counts are produced.", "Understand the code"),
        "developer": ("Developer guide", "Add an endpoint, GraphClient method, setting, error, or model field.", "Build and maintain"),
        "review": ("Code review", "Current implementation findings with impact and suggested follow-up.", "Build and maintain"),
        "resources": ("PDFs and publishing", "Preview the project guides and publish this static site with GitHub Pages.", "Build and maintain"),
    }
    (SITE / "assets" / "site.css").write_text(CSS + CSS_OVERRIDES + endpoint_maps.CSS, encoding="utf-8")
    (SITE / "assets" / "site.js").write_text(JS + endpoint_maps.JS, encoding="utf-8")
    for page_id, (title, subtitle, section) in pages.items():
        destination = SITE / dict((key, href) for key, _, href, _ in PAGES)[page_id]
        destination.write_text(shell(page_id, title, subtitle, page_content(page_id), section), encoding="utf-8")


if __name__ == "__main__":
    main()
